"""Decode video, preserve timestamps and run the actual pretrained detector."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import cv2
import numpy as np
import imageio_ffmpeg

from .setup_model import MODEL

CONNECTIONS = [(11,12),(11,23),(12,24),(23,24),(11,13),(13,15),
               (12,14),(14,16),(23,25),(25,27),(24,26),(26,28),(27,31),(28,32)]


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while b := stream.read(1024*1024):
            h.update(b)
    return h.hexdigest()


@dataclass
class Track:
    world: np.ndarray
    image: np.ndarray
    confidence: np.ndarray
    times: np.ndarray
    frames: list
    source_indices: np.ndarray
    metadata: dict

    def save(self,path):
        np.savez_compressed(path,world=self.world,image=self.image,confidence=self.confidence,
                            times=self.times,source_indices=self.source_indices,
                            metadata_json=np.array(json.dumps(self.metadata)))


def probe(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError('Wybierz istniejący plik wideo.')
    if path.stat().st_size > 1024**3:
        raise ValueError('Maksymalny rozmiar pliku to 1 GB.')
    cap = cv2.VideoCapture(str(path))
    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not cap.isOpened() or not np.isfinite(fps) or fps<=0 or count<2:
            raise ValueError('Nie można odczytać filmu lub jego częstotliwości klatek. Spróbuj MP4 H.264.')
        return {'fps':fps,'frames':count,'duration':count/fps,
                'width':int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), 'height':int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}
    finally:
        cap.release()


def extract(path,start=0,end=0,target_fps=12,progress=lambda *_:None):
    import mediapipe as mp
    from mediapipe.tasks.python import vision
    if not MODEL.exists():
        raise ValueError('Brak modelu. Uruchom: python -m video_poc.setup_model')
    if not np.isfinite(target_fps) or not 6<=target_fps<=20:
        raise ValueError('Częstotliwość próbkowania musi wynosić od 6 do 20.')
    info = probe(path)
    start,end = float(start),float(end) or info['duration']
    if not 0<=start<end<=info['duration']+.05:
        raise ValueError('Nieprawidłowy przedział czasu filmu.')
    if end-start>60:
        raise ValueError('Wybierz fragment do 60 sekund, najlepiej jedno pełne powtórzenie.')
    if end-start<.5:
        raise ValueError('Fragment musi mieć przynajmniej 0,5 sekundy.')
    step = max(1,int(round(info['fps']/target_fps)))
    cap = cv2.VideoCapture(str(path))
    first = int(np.ceil(start*info['fps']))
    cap.set(cv2.CAP_PROP_POS_FRAMES,first)
    options = vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.VIDEO,num_poses=2,
        min_pose_detection_confidence=.5,min_pose_presence_confidence=.5,min_tracking_confidence=.5)
    worlds,images,confidences,times,frames,indices = [],[],[],[],[],[]
    multiple = 0
    frame_index = first
    last_timestamp = -1
    timestamp_fallbacks = 0
    try:
        with vision.PoseLandmarker.create_from_options(options) as detector:
            while frame_index/info['fps']<end:
                ok,bgr = cap.read()
                if not ok:
                    break
                if (frame_index-first)%step:
                    frame_index+=1
                    continue
                decoded = cap.get(cv2.CAP_PROP_POS_MSEC)/1000
                # Prefer decoder timestamps; explicit FPS fallback when unavailable/nonmonotonic.
                timestamp = int(round(decoded*1000)) if np.isfinite(decoded) else -1
                if not np.isfinite(decoded) or timestamp<=last_timestamp or (frame_index>0 and timestamp==0):
                    timestamp = max(last_timestamp+1,int(round(frame_index/info['fps']*1000)))
                    timestamp_fallbacks+=1
                last_timestamp = timestamp
                if timestamp/1000>=end:
                    break
                h,w = bgr.shape[:2]
                resized = cv2.resize(bgr,(int(round(w*min(1,480/max(h,w)))),int(round(h*min(1,480/max(h,w))))))
                rgb = np.ascontiguousarray(cv2.cvtColor(resized,cv2.COLOR_BGR2RGB))
                result = detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),timestamp)
                world = np.full((33,3),np.nan)
                image = np.full((33,2),np.nan)
                confidence = np.zeros(33)
                if len(result.pose_landmarks)==1 and len(result.pose_world_landmarks)==1:
                    world = np.array([[v.x,v.y,v.z] for v in result.pose_world_landmarks[0]])
                    image = np.array([[v.x,v.y] for v in result.pose_landmarks[0]])
                    confidence = np.array([min(v.visibility or 0,v.presence or 0) for v in result.pose_landmarks[0]])
                multiple += int(len(result.pose_landmarks)>1)
                worlds.append(world); images.append(image); confidences.append(confidence)
                times.append(timestamp/1000); frames.append(resized); indices.append(frame_index)
                progress(min(1,(frame_index/info['fps']-start)/(end-start)),'Estymacja szkieletu')
                frame_index+=1
    finally:
        cap.release()
    if len(worlds)<6:
        raise ValueError('Za mało klatek w wybranym fragmencie.')
    metadata = dict(info,source_sha256=sha256(path),filename=Path(path).name,start=start,end=end,
                    estimator='MediaPipe Pose Landmarker Full',model_sha256=sha256(MODEL),
                    timestamps_fallback_count=timestamp_fallbacks,multiple_person_frames=multiple,
                    coordinates='MediaPipe world coordinates, unvalidated monocular scale',
                    selected_person_policy='exactly one detection; ambiguous frames rejected')
    return Track(np.asarray(worlds),np.asarray(images),np.asarray(confidences),np.asarray(times),frames,np.asarray(indices),metadata)


def draw(frame,points,confidence,label):
    canvas = frame.copy()
    h,w = canvas.shape[:2]
    for a,b in CONNECTIONS:
        if min(confidence[a],confidence[b])>=.5 and np.isfinite(points[[a,b]]).all():
            aa = tuple(np.round(points[a]*[w,h]).astype(int))
            bb = tuple(np.round(points[b]*[w,h]).astype(int))
            cv2.line(canvas,aa,bb,(60,210,190),2,cv2.LINE_AA)
    for j,point in enumerate(points):
        if confidence[j]>=.5 and np.isfinite(point).all():
            cv2.circle(canvas,tuple(np.round(point*[w,h]).astype(int)),3,(0,160,255),-1)
    cv2.rectangle(canvas,(0,0),(w,32),(26,36,46),-1)
    cv2.putText(canvas,label,(10,22),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1,cv2.LINE_AA)
    return canvas


def encode_video(frames,path,fps=12):
    iterator = iter(frames)
    first = next(iterator)
    h,w = first.shape[:2]
    # H264/yuv420p is playable in the browser; imageio bundles ffmpeg locally.
    writer = imageio_ffmpeg.write_frames(str(path),(w,h),fps=fps,codec='libx264',
        pix_fmt_in='bgr24',pix_fmt_out='yuv420p',macro_block_size=2,ffmpeg_log_level='error',
        output_params=['-movflags','+faststart'])
    writer.send(None)
    try:
        writer.send(first)
        for frame in iterator:
            writer.send(frame)
    finally:
        writer.close()


def paired_frames(query,reference,mapping):
    def tile(frame):
        h,w = frame.shape[:2]
        ratio = min(480/w,400/h)
        resized = cv2.resize(frame,(int(w*ratio),int(h*ratio)))
        result = np.full((400,480,3),245,np.uint8)
        y,x = (400-resized.shape[0])//2,(480-resized.shape[1])//2
        result[y:y+resized.shape[0],x:x+resized.shape[1]] = resized
        return result
    for i,j in enumerate(mapping):
        a = draw(query.frames[i],query.image[i],query.confidence[i],f'YOUR VIDEO   {query.times[i]:.2f}s')
        b = draw(reference.frames[j],reference.image[j],reference.confidence[j],f'REFERENCE   {reference.times[j]:.2f}s')
        yield np.concatenate([tile(a),tile(b)],axis=1)
