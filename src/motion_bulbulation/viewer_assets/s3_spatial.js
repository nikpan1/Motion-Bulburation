/* Local WebGL 1 renderer, revision articulated-solids-1. */
const S3Spatial = (() => {
  const REVISION = 'articulated-solids-1';
  const palette = {query:[.09,.53,.57],reference:[.77,.43,.12],corrected:[.52,.33,.82],
    assumption:[.56,.62,.66],highlight:[.22,.69,.96],joints:[.18,.25,.31],grid:[.78,.83,.87]};
  const jointNames = {
    hip_l:['Lewe biodro','left_hip_flexion'], hip_r:['Prawe biodro','right_hip_flexion'],
    walker_knee_l:['Lewe kolano','left_knee_flexion'], walker_knee_r:['Prawe kolano','right_knee_flexion'],
    ankle_l:['Lewy staw skokowy','left_ankle_dorsiflexion','ankle_angle_l'],
    ankle_r:['Prawy staw skokowy','right_ankle_dorsiflexion','ankle_angle_r'],
    acromial_l:['Lewy bark',null,'arm_flex_l'], acromial_r:['Prawy bark',null,'arm_flex_r'],
    elbow_l:['Lewy łokieć',null,'elbow_flex_l'], elbow_r:['Prawy łokieć',null,'elbow_flex_r'],
    radius_hand_l:['Lewy nadgarstek',null,'wrist_flex_l'], radius_hand_r:['Prawy nadgarstek',null,'wrist_flex_r'],
    back:['Tułów',null,'lumbar_extension'],
  };
  const markedSegments = {
    hip:['thigh'], walker_knee:['thigh','shank'], ankle:['foot'], acromial:['upper_arm'],
    elbow:['upper_arm','forearm'], radius_hand:['forearm','hand'],
  };
  const vertexSource = [
    'attribute vec3 point; attribute vec3 normal;',
    'uniform mat4 world; uniform mat4 view; uniform mat3 normals;',
    'varying vec3 direction;',
    'void main() { direction=normals*normal; gl_Position=view*world*vec4(point,1.); }',
  ].join('\n');
  const fragmentSource = [
    'precision mediump float;', 'varying vec3 direction;',
    'uniform vec4 color; uniform float lit;',
    'void main(){',
    'vec3 n=normalize(direction); vec3 light=normalize(vec3(-.3,.8,.55));',
    'float shade=.62+.38*max(dot(n,light),0.);',
    'float gloss=pow(max(dot(n,normalize(vec3(-.15,.45,1.))),0.),14.);',
    'gl_FragColor=vec4(color.rgb*mix(1.,shade,lit)+vec3(gloss*.13*lit),color.a); }',
  ].join('\n');
  const renderers = new WeakMap();
  const timingRows = new WeakMap();
  const ident = [[1,0,0],[0,1,0],[0,0,1]];
  const origin = [0,0,0];
  const add = (a,b) => a.map((x,i)=>x+b[i]);
  const scale = (a,b) => a.map(x=>x*b);
  const minus = (a,b) => a.map((x,i)=>x-b[i]);
  const dot = (a,b) => a.reduce((sum,v,i)=>sum+v*b[i],0);
  const normal = a => scale(a,1/(Math.hypot(...a)||1));
  const column = (matrix,i) => matrix.map(row=>row[i]);
  const rotate = (r,p) => r.map(row=>dot(row.slice(0,3),p));
  const transform = (r,p) => add(rotate(r,p),column(r,3));
  const columns = (matrix,indices) => new Float32Array(indices.flatMap(i=>matrix.map(row=>row[i])));
  const multiply = (a,b) => a.map(row=>b[0].map((_,i)=>dot(row,column(b,i))));
  const matrix4 = (r,p) => r.map((row,i)=>[...row,p[i]]).concat([[0,0,0,1]]);
  function supportAt(scene, segment, frame) {
    if (frame<0 || !scene.full_body_fit?.segment_support?.[segment]) return null;
    if (!timingRows.has(scene))
      timingRows.set(scene,new Map(scene.timing.frame_indices.map((index,row)=>[index,row])));
    return scene.full_body_fit.segment_support[segment][timingRows.get(scene).get(frame)];
  }

  function mesh(rows, cols) {
    const vertices = [], indices = [];
    for (let i=0;i<=rows;i++) for (let j=0;j<=cols;j++) {
      const theta=i*Math.PI/rows, phi=j*2*Math.PI/cols;
      vertices.push(Math.sin(theta)*Math.cos(phi),Math.cos(theta),Math.sin(theta)*Math.sin(phi));
      if (i<rows && j<cols) {
        const k=i*(cols+1)+j;
        indices.push(k,k+1,k+cols+1,k+1,k+cols+2,k+cols+1);
      }
    }
    return {vertices,indices};
  }

  function create(canvas) {
    const gl=canvas.getContext('webgl',{alpha:false,antialias:true,preserveDrawingBuffer:true});
    if (!gl) return null;
    const program=gl.createProgram();
    for (const [type,source] of [[gl.VERTEX_SHADER,vertexSource],[gl.FRAGMENT_SHADER,fragmentSource]]) {
      const shader=gl.createShader(type);
      gl.shaderSource(shader,source);gl.compileShader(shader);
      if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) {
        console.error(REVISION,gl.getShaderInfoLog(shader));
        return null;
      }
      gl.attachShader(program,shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) return null;
    gl.useProgram(program);
    const attribute=Object.fromEntries(['point','normal'].map(name=>[name,gl.getAttribLocation(program,name)]));
    const uniform=Object.fromEntries(['world','view','normals','color','lit'].map(name=>[name,gl.getUniformLocation(program,name)]));
    const buffers=(rows,cols)=>{
      const {vertices,indices}=mesh(rows,cols),vertex=gl.createBuffer(),index=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,vertex);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,index);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW);
      return {vertex,index,count:indices.length};
    };
    const line=gl.createBuffer();
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.clearColor(.953,.968,.978,1);
    return {gl,attribute,uniform,detail:buffers(12,20),low:buffers(6,10),line,hit:[],previous:null,slow:0,signature:null};
  }

  function view(camera, pivot, vertical, width, height) {
    const cy=Math.cos(camera.yaw),sy=Math.sin(camera.yaw),cp=Math.cos(camera.pitch),sp=Math.sin(camera.pitch);
    const basis=[[cy,0,sy],[sp*sy,cp,-sp*cy],[-cp*sy,sp,cp*cy]];
    const translation=add(scale(rotate(basis,pivot),-1),[camera.panX*vertical,camera.panY*vertical,0]);
    const fit=2.05*camera.zoom/vertical;
    const projection=[[fit*height/width,0,0,0],[0,fit,0,0],[0,0,-.35/vertical,0],[0,0,0,1]];
    return multiply(projection,matrix4(basis,translation));
  }

  function drawSolid(renderer, dimensions, position, orientation, color, opacity=1) {
    const {gl,uniform}=renderer;
    const world=orientation.map((row,i)=>row.map((v,j)=>v*dimensions[j]).concat(position[i])).concat([[0,0,0,1]]);
    const normals=orientation.map(row=>row.map((v,j)=>v/dimensions[j]));
    gl.uniformMatrix4fv(uniform.world,false,columns(world,[0,1,2,3]));
    gl.uniformMatrix3fv(uniform.normals,false,columns(normals,[0,1,2]));
    gl.uniform4fv(uniform.color,[...color,opacity]);gl.uniform1f(uniform.lit,1);
    gl.drawElements(gl.TRIANGLES,renderer.active.count,gl.UNSIGNED_SHORT,0);
  }

  function drawLines(renderer, lines, color) {
    if (!lines.length) return;
    const {gl,attribute,uniform,line}=renderer;
    gl.bindBuffer(gl.ARRAY_BUFFER,line);
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(lines.flat()),gl.DYNAMIC_DRAW);
    gl.vertexAttribPointer(attribute.point,3,gl.FLOAT,false,0,0);
    gl.disableVertexAttribArray(attribute.normal);gl.vertexAttrib3f(attribute.normal,0,1,0);
    gl.uniformMatrix4fv(uniform.world,false,columns(matrix4(ident,origin),[0,1,2,3]));
    gl.uniformMatrix3fv(uniform.normals,false,columns(ident,[0,1,2]));
    gl.uniform4fv(uniform.color,[...color,1]);gl.uniform1f(uniform.lit,0);
    gl.drawArrays(gl.LINES,0,lines.length);
  }

  function jointWorld(frame, name) {
    const joint=frame.joint_frames[name];
    return joint ? column(joint.parent,3) : null;
  }

  function angleArc(frame, joint, radius) {
    if (!joint?.startsWith('walker_knee_')) return [];
    const side=joint.at(-1), center=jointWorld(frame,joint);
    const hip=jointWorld(frame,'hip_'+side), ankle=jointWorld(frame,'ankle_'+side);
    if (!hip || !center || !ankle) return [];
    const a=normal(minus(hip,center)), b=normal(minus(ankle,center));
    const cos=Math.max(-1,Math.min(1,dot(a,b)));
    const angle=Math.acos(cos), tangent=normal(minus(b,scale(a,cos)));
    if (Math.abs(Math.sin(angle))<1e-4) return [];
    const points=Array.from({length:22},(_,index)=>{
      const t=angle*index/21;
      return add(center,scale(add(scale(a,Math.cos(t)),scale(tangent,Math.sin(t))),radius));
    });
    return points.slice(1).flatMap((end,i)=>[points[i],end]);
  }

  function displacementArrow(before, after, joint, threshold) {
    if (!joint?.startsWith('walker_knee_')) return [];
    const name='ankle_'+joint.at(-1);
    const base=jointWorld(before,name), tip=jointWorld(after,name);
    if (!base || !tip) return [];
    const delta=minus(tip,base), length=Math.hypot(...delta);
    if (length<threshold) return [];
    const direction=scale(delta,1/length);
    const back=minus(tip,scale(direction,Math.min(length*.35,threshold*4)));
    const wing=scale(normal([-direction[1],direction[0],0]),Math.min(length*.18,threshold*2));
    return [base,tip,tip,add(back,wing),tip,minus(back,wing)];
  }

  function hitTest(canvas,x,y) {
    const rect=canvas.getBoundingClientRect(), renderer=renderers.get(canvas);
    if (!renderer) return null;
    const local=[x-rect.left,y-rect.top];
    return renderer.hit.filter(h=>Math.hypot(h.x-local[0],h.y-local[1])<h.radius)
      .sort((a,b)=>Math.hypot(a.x-local[0],a.y-local[1])-Math.hypot(b.x-local[0],b.y-local[1]))[0]?.joint || null;
  }

  function draw(canvas, models, camera, selectedJoint) {
    const rect=canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return 'hidden';
    if (!renderers.has(canvas)) renderers.set(canvas,create(canvas));
    const renderer=renderers.get(canvas);
    if (!renderer || renderer.gl.isContextLost()) return 'webgl_unavailable';
    const {gl,attribute,uniform}=renderer;
    const scaleFactor=Math.min(1.6,window.devicePixelRatio||1);
    const width=Math.round(rect.width*scaleFactor),height=Math.round(rect.height*scaleFactor);
    const signature=JSON.stringify([width,height,camera,selectedJoint,
      models.map(({scene,frame,role})=>[scene.interpretation_sha256,frame.frame_index,role,scene.geometry_sha256])]);
    if (renderer.signature===signature) return models.length ? 'ok' : 'no_frame';
    renderer.signature=signature;
    if (canvas.width!==width || canvas.height!==height) {canvas.width=width;canvas.height=height;}
    gl.viewport(0,0,width,height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    renderer.hit=[];
    if (!models.length) return 'no_frame';
    const now=performance.now();
    if (renderer.previous && now-renderer.previous<120 && now-renderer.previous>34) renderer.slow++;
    else renderer.slow=Math.max(0,renderer.slow-1);
    renderer.previous=now;
    renderer.active=renderer.slow>3 ? renderer.low : renderer.detail;
    canvas.dataset.detail=renderer.slow>3 ? 'low' : 'full';
    const first=models[0], displacement=first.scene.thigh_length;
    const pivot=column(first.scene.neutral.bodies.pelvis,3);
    const viewMatrix=view(camera,pivot,displacement*4.55,width,height);
    gl.uniformMatrix4fv(uniform.view,false,columns(viewMatrix,[0,1,2,3]));
    const span=displacement*2.3, level=pivot[1]-displacement*2.34, lines=[];
    for(let i=-4;i<=4;i++) {
      const t=i*span/4;
      lines.push([pivot[0]-span,level,pivot[2]+t],[pivot[0]+span,level,pivot[2]+t],
        [pivot[0]+t,level,pivot[2]-span],[pivot[0]+t,level,pivot[2]+span]);
    }
    gl.enableVertexAttribArray(attribute.point);drawLines(renderer,lines,palette.grid);
    gl.enableVertexAttribArray(attribute.normal);
    gl.bindBuffer(gl.ARRAY_BUFFER,renderer.active.vertex);
    gl.vertexAttribPointer(attribute.point,3,gl.FLOAT,false,0,0);
    gl.vertexAttribPointer(attribute.normal,3,gl.FLOAT,false,0,0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,renderer.active.index);
    for(const {scene,frame,role} of models) {
      const ghost=role==='corrected' && models.some(m=>m.role==='query');
      const opacity=ghost ? .42 : role==='reference' && models.length>1 ? .7 : 1;
      gl.depthMask(!ghost);
      for(const [id,segment] of Object.entries(scene.segments)) {
        const matrix=frame.bodies[segment.body], rotation=matrix.map(row=>row.slice(0,3));
        const side=selectedJoint?.endsWith('_l')?'left_':selectedJoint?.endsWith('_r')?'right_':'';
        const highlighted=selectedJoint==='back' ? id==='trunk'
          : side && markedSegments[selectedJoint.slice(0,-2)]?.some(name=>id===side+name);
        const support=supportAt(scene,id,frame.frame_index);
        const unobserved=segment.supported_frames && frame.frame_index>=0
          ? !segment.supported_frames.includes(frame.frame_index)
          : segment.interpretation==='unobserved_assumption';
        const color=role==='corrected' ? palette.corrected : highlighted ? palette.highlight
          : unobserved ? palette.assumption
          : support==='partially_constrained' ? palette[role].map((value,i)=>.66*value+.34*palette.assumption[i])
          : palette[role];
        drawSolid(renderer,segment.radii,transform(matrix,segment.center),multiply(rotation,segment.rotation),color,opacity);
      }
      for(const joint of Object.keys(jointNames)) {
        const world=jointWorld(frame,joint);
        if (!world) continue;
        drawSolid(renderer,[1,1,1].map(n=>n*scene.joint_radius),world,ident,
          ghost ? palette.corrected : joint===selectedJoint ? palette.highlight : palette.joints,opacity);
        if (ghost) continue;
        const clip=viewMatrix.map(row=>dot(row,[...world,1]));
        const radius=Math.max(10,scene.joint_radius*2*rect.height/(scene.thigh_length*4.55));
        renderer.hit.push({joint,x:(clip[0]+1)*rect.width/2,y:(1-clip[1])*rect.height/2,radius});
      }
    }
    gl.depthMask(true);
    if (selectedJoint) {
      gl.disable(gl.DEPTH_TEST);
      for (const {scene,frame,role} of models) drawLines(renderer,angleArc(frame,selectedJoint,scene.thigh_length*.38),palette[role]);
      const query=models.find(model=>model.role==='query'), corrected=models.find(model=>model.role==='corrected');
      if (query && corrected) drawLines(renderer,displacementArrow(query.frame,corrected.frame,selectedJoint,query.scene.thigh_length*.012),palette.corrected);
      gl.enable(gl.DEPTH_TEST);
    }
    return 'ok';
  }

  return {draw,hitTest,jointNames,revision:REVISION,reset: canvas => renderers.delete(canvas)};
})();
