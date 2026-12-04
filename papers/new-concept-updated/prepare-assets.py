"""Generate document wrappers, bibliography and exact TikZ architecture figures."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def write(name, content):
    target = ROOT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.strip() + '\n', encoding='utf-8')

SOURCES = [
('motionbert','W. Zhu et al.','MotionBERT: A Unified Perspective on Learning Human Motion Representations','ICCV, 2023','https://arxiv.org/abs/2210.06551','Temporal 3D pose estimation'),
('mbcode','W. Zhu et al.','MotionBERT: official inference documentation','Official implementation; accessed 27 November 2026','https://github.com/Walter0807/MotionBERT/blob/main/docs/inference.md','Input convention and checkpoint preparation'),
('yolo','Ultralytics','Pose Estimation with Ultralytics YOLO','Official documentation; accessed 27 November 2026','https://docs.ultralytics.com/tasks/pose/','2D keypoints and pilot detector'),
('posemamba','Y. Huang, J. Liu, K. Xian and R. C. Qiu','PoseMamba: Monocular 3D Human Pose Estimation with Bidirectional Global-Local Spatio-Temporal State Space Model','AAAI, 2025','https://arxiv.org/abs/2408.03540','Alternative temporal estimator'),
('wham','S. Shin, J. Kim, E. Halilaj and M. J. Black','WHAM: Reconstructing World-grounded Humans with Accurate 3D Motion','CVPR, 2024','https://arxiv.org/abs/2312.07531','World-oriented reconstruction'),
('gvhmr','Z. Shen et al.','World-Grounded Human Motion Recovery via Gravity-View Coordinates','SIGGRAPH Asia, 2024','https://arxiv.org/abs/2409.06662','Gravity-view representation'),
('opensim','A. Seth et al.','OpenSim: Simulating musculoskeletal dynamics and neuromuscular control to study human and animal movement','PLOS Computational Biology 14(7), e1006223, 2018','https://doi.org/10.1371/journal.pcbi.1006223','Explicit body modelling'),
('ik','J. L. Hicks','How Inverse Kinematics Works','OpenSim documentation, 2018','https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090047','Weighted observation fitting'),
('opencap','S. D. Uhlrich et al.','OpenCap: Human movement dynamics from smartphone videos','PLOS Computational Biology 19(10), e1011462, 2023','https://doi.org/10.1371/journal.pcbi.1011462','Multi-camera video biomechanics'),
('ocmono','S. Gilon, E. Y. Miller and S. D. Uhlrich','OpenCap Monocular: 3D Human Kinematics and Musculoskeletal Dynamics from a Single Smartphone Video','Preprint, arXiv:2603.24733, 2026','https://arxiv.org/abs/2603.24733','Related monocular biomechanics; preprint status'),
('aifit','M. Fieraru, M. Zanfir, S. C. Pirlea, V. Olaru and C. Sminchisescu','AIFit: Automatic 3D Human-Interpretable Feedback Models for Fitness Training','CVPR, pp. 9919--9928, 2021','https://openaccess.thecvf.com/content/CVPR2021/html/Fieraru_AIFit_Automatic_3D_Human-Interpretable_Feedback_Models_for_Fitness_Training_CVPR_2021_paper.html','Reference-based interpretable feedback'),
('zhao','Z. Zhao et al.','3D Pose Based Feedback for Physical Exercises','ACCV, pp. 1316--1332, 2022','https://arxiv.org/abs/2208.03257','Learned exercise correction'),
('expertaf','K. Ashutosh, T. Nagarajan, G. Pavlakos, K. Kitani and K. Grauman','ExpertAF: Expert Actionable Feedback from Video','CVPR, pp. 13582--13594, 2025','https://vision.cs.utexas.edu/projects/ExpertAF/','Multimodal coaching and expert demonstrations'),
('stgcn','S. Yan, Y. Xiong and D. Lin','Spatial Temporal Graph Convolutional Networks for Skeleton-Based Action Recognition','AAAI, 2018','https://arxiv.org/abs/1801.07455','Graph encoder inspiration, not a correction checkpoint'),
('softdtw','M. Cuturi and M. Blondel','Soft-DTW: a Differentiable Loss Function for Time-Series','ICML, PMLR 70:894--903, 2017','https://proceedings.mlr.press/v70/cuturi17a.html','Temporal correspondence and differentiable losses'),
('mdm','G. Tevet et al.','Human Motion Diffusion Model','ICLR, 2023','https://arxiv.org/abs/2209.14916','Optional conditional motion visualisation'),
('motionfix','N. Athanasiou, A. Cseke, M. Diomataris, M. J. Black and G. Varol','MotionFix: Text-Driven 3D Human Motion Editing','SIGGRAPH Asia, 2024','https://arxiv.org/abs/2408.00712','Source-target-text motion editing'),
('rehab',r'A. \v{C}ernek et al.','REHAB24-6: A multi-modal dataset of physical rehabilitation exercises','Zenodo dataset, 2024; institutional description, 2025','https://doi.org/10.5281/zenodo.13305826','Data scope; institutional verification: https://www.muni.cz/en/research/publications/2562137'),
('fit3d','M. Fieraru et al.','Fit3D dataset','Author-maintained project resource associated with AIFit, 2021','https://fit3d.imar.ro/','Potential external exercise dataset'),
('kimore','M. Capecci et al.','The KIMORE Dataset: KInematic Assessment of MOvement and Clinical Scores for Remote Monitoring of Physical REhabilitation','IEEE Transactions on Neural Systems and Rehabilitation Engineering, 2019','https://doi.org/10.1109/TNSRE.2019.2923060','Clinical assessment resource; author metadata: https://iris.univpm.it/handle/11566/267561'),
('lsq','SciPy developers',r'scipy.optimize.least\_squares','Official documentation; accessed 27 November 2026','https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html','Bounded nonlinear least squares'),
('slsqp','SciPy developers',"minimize(method='SLSQP')",'Official documentation; accessed 27 November 2026','https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html','Constrained numerical correction'),
('savgol','SciPy developers',r'scipy.signal.savgol\_filter','Official documentation; accessed 27 November 2026','https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_filter.html','Temporal smoothing'),
('peaks','SciPy developers',r'scipy.signal.find\_peaks','Official documentation; accessed 27 November 2026','https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html','Candidate repetition boundaries'),
]
bib = ['\\begin{thebibliography}{99}']
labels = ['\\makeatletter']
for i,(key,author,title,venue,url,role) in enumerate(SOURCES,1):
    bib.append(r'\bibitem['+str(i)+']{'+key+'} '+author+r'. \textit{'+title+'}. '+venue+r'. \url{'+url+'}.')
    labels.append(r'\@namedef{b@'+key+'}{'+str(i)+'}')
bib.append(r'\end{thebibliography}')
labels.append(r'\makeatother')
write('bibliography.tex','\n'.join(bib))
write('citation-labels.tex','\n'.join(labels))
write('sources.json',json.dumps([dict(key=s[0],authors=s[1],title=s[2],publication=s[3],url=s[4],role=s[5],checked='2026-11-27') for s in SOURCES],ensure_ascii=False,indent=2))

def node(name,label,x,y,style='stage',width=None):
    extra='' if width is None else f',text width={width}cm'
    return rf'\node[{style}{extra}] ({name}) at ({x},{y}) {{{label}}};'
def edge(a,b,style='flow',route='--',label=''):
    return rf'\draw[{style}] ({a}) {route} '+(rf'node[midway,fill=white,font=\scriptsize]{{{label}}} ' if label else '')+rf'({b});'
def diagram(name,nodes,edges):
    write('figures/'+name+'.tex','\n'.join([r'\begin{tikzpicture}[x=1cm,y=-1cm]',*nodes,*edges,r'\end{tikzpicture}']))

diagram('overview',[
node('u',r'\textbf{1. User video}\\One person; same exercise',-3.8,0),
node('r',r'\textbf{1. Correct reference video}\\Accepted demonstration',3.8,0),
node('s',r'\textbf{Optional task description}\\Structured specification; future text compiler',0,1.55,'opt',14),
node('p',r'\textbf{2. Shared pose estimation}\\YOLO26s-pose $\rightarrow$ named adapter $\rightarrow$ MotionBERT',0,3.1,'wide'),
node('a',r'\textbf{3--4. Quality, features and correspondence}\\MAD; short-gap interpolation; Savitzky--Golay; banded DTW',0,4.8,'wide'),
node('g',r'\textbf{G0: geometric control}\\Feature differences; no explicit IK',-3.8,6.6),
node('m',r'\textbf{5. Model-assisted path}\\Person-specific model; bounded IK',3.8,6.6),
node('c',r'\textbf{6. Correction proposals}\\G0/R1: semantic feature targets\\O1: local B-splines and SLSQP',0,8.5,'wide'),
node('v',r'\textbf{7. Candidate checks}\\Common evidence gates; V1/O1 add model realisation and FK checks',0,10.45,'wide'),
node('o',r'\textbf{8. Selection and evidence-linked feedback}\\Pareto ranking; instruction or reason for abstention\\Deterministic skeleton view',0,12.4,'wide'),
node('d',r'\textbf{Optional diffusion view}\\Approved motion; fidelity gate',-3.8,14.4,'opt'),
node('l',r'\textbf{Optional language rendering}\\Preserve verified evidence fields',3.8,14.4,'opt'),
], [edge('u.south','p.north','flow','|-'),edge('r.south','p.north','flow','|-'),edge('s.east','c.east','optional','-|'),edge('p','a'),edge('a','g'),edge('a','m'),edge('g','c'),edge('m','c'),edge('c','v'),edge('v','o'),edge('o','d','optional'),edge('o','l','optional')])

diagram('intake',[
node('v','Videos and recording metadata',-3.8,0),node('t','Optional description or form',3.8,0,'opt'),
node('q',r'Decode and timestamp checks\\Person and exercise selection',-3.8,1.8),node('p',r'Feature registry and schema checks\\Optional LLM proposal',3.8,1.8),
node('o','Validated video records',-3.8,3.6),node('s',r'TaskSpecification\\Supported fields and unresolved requests',3.8,3.6),
],[edge('v','q'),edge('q','o'),edge('t','p','optional'),edge('p','s'),edge('s.west','o.east','optional','--','analysis context')])

diagram('perception',[
node('f','Timestamped RGB frames',-3.8,0),node('d',r'YOLO26s-pose\\Single-person association',3.8,0),
node('j',r'Named landmark adapter\\Confidence and derived-point masks',3.8,1.8),node('m',r'MotionBERT\\Checkpoint-compatible 2D sequence',-3.8,1.8),
node('g',r'Median/MAD quality flags\\Short-gap linear interpolation',-3.8,3.6),node('s',r'Savitzky--Golay filtering\\Preserve timestamps and masks',3.8,3.6),
node('o','Shared cached 3D observations and feature-validity information',0,5.4,'wide'),
],[edge('f','d'),edge('d','j'),edge('j','m'),edge('m','g'),edge('g','s'),edge('s','o')])

diagram('alignment',[
node('j','Shared 3D observations',-3.8,0),node('f',r'Vector angles; normalised distances\\Coordinate-frame validity checks',3.8,0),
node('b',r'Annotated repetition boundaries\\Optional peaks and state machine',3.8,1.8),node('d',r'Banded DTW\\Monotonicity and path-step limits',-3.8,1.8),
node('a',r'Frozen user-reference path\\Separate duration features',-3.8,3.6),node('w',r'Persistent feature discrepancy\\Task weights and tolerances',3.8,3.6),
],[edge('j','f'),edge('f','b'),edge('b','d'),edge('d','a'),edge('a','w')])

diagram('reconstruction',[
node('p','Shared observations and masks',-3.8,0),node('l',r'Robust segment proportions\\Supported-coordinate configuration',3.8,0),
node('ik',r'Bounded trust-region IK\\Observation loss and temporal penalty',0,1.8,'wide'),
node('e',r'Fit residual and observability checks\\Retain original observations',0,3.6,'wide'),
node('o','Model coordinates and FK positions',-3.8,5.4),node('f',r'Shared geometric feature extractor\\Same definitions as control',3.8,5.4),
],[edge('p','ik'),edge('l','ik'),edge('ik','e'),edge('e','o'),edge('o','f')])

diagram('correction',[
node('t',r'Persistent discrepancy and phase\\Fixed correspondence; task priorities',-3.8,0),node('q',r'Reconstructed movement\\User segment lengths and bounds',3.8,0),
node('b',r'Local coordinate groups\\Cubic B-splines with boundary envelope',0,1.8,'wide'),
node('o',r'SLSQP with deterministic starts\\Smallest cost meeting improvement target',0,3.6,'wide'),
node('v',r'FK recomputation and checks\\Bounds; continuity; preserved features',0,5.4,'wide'),
node('r',r'Pareto filter and tie-break\\Candidate or explicit no-candidate status',0,7.2,'wide'),
],[edge('t','b'),edge('q','b'),edge('b','o'),edge('o','v'),edge('v','r')])

diagram('output',[
node('r',r'Accepted candidate and evidence\\Frames; effects; constraints; stability',0,0,'wide'),
node('t',r'Deterministic text templates\\Region; phase; direction; reason',-3.8,1.8),node('f',r'Deterministic renderer\\Observed and proposed motion',3.8,1.8),
node('d',r'Optional diffusion adaptation\\Approved trajectory and edit mask',3.8,3.8,'opt'),node('c',r'Fidelity comparison\\Feature, phase and preservation errors',-3.8,3.8),
node('o',r'FeedbackRecord and approved display\\Failed generation retains deterministic view',0,5.8,'wide'),
],[edge('r','t'),edge('r','f'),edge('f','d','optional'),edge('d','c','optional'),edge('c','o','optional'),edge('t','o')])

diagram('experiment',[
node('s',r'Shared participants, reference policy and observations\\Frozen features, task context and primary alignment',0,0,'wide'),
node('g','G0: geometric cue',-3.8,1.8),node('r','R1: reconstruction plus same cue policy',3.8,1.8),
node('o','O1: constrained generation and checks',-3.8,3.6),node('v','V1: target realisation and selection',3.8,3.6),
node('e',r'Blinded common-format evaluation\\Expert appropriateness; coverage; unnecessary cues',0,5.4,'wide'),
],[edge('s','g'),edge('s','r'),edge('r','v'),edge('v','o'),edge('g.south','e.west','flow','|-'),edge('o','e'),edge('v','e')])

def article(title,body,bibliography=False,options='11pt,a4paper'):
    return '\n'.join([r'\documentclass['+options+r']{article}',r'\input{preamble}',r'\input{citation-labels}',r'\begin{document}',r'\selectlanguage{english}',r'\doctitle{'+title+r'}{27 November 2026}',body,(r'\clearpage\input{bibliography}' if bibliography else ''),r'\end{document}'])
write('overview.tex',article('Project overview',r'\input{chapters/overview}'))
write('introduction.tex',r'\documentclass[11pt,a4paper]{article}'+'\n'+r'\input{preamble}\input{citation-labels}\pagestyle{plain}\setstretch{1.04}'+'\n'+r'\begin{document}\section*{Introduction}\input{chapters/introduction}\end{document}')
write('abstracts.tex',article('Abstract',r'\input{chapters/abstract-en}\clearpage\selectlanguage{polish}\section*{Streszczenie}\input{chapters/abstract-pl}'))
for name,title,chapter in [('literature-review','Literature review','literature'),('problem-statement','Problem formulation','problem'),('architecture','Solution architecture','architecture'),('evaluation','Evaluation protocol','evaluation')]:
    write(name+'.tex',article(title,r'\input{chapters/'+chapter+'}',True))
write('references.tex',article('References',r'\input{bibliography}'))
figure_titles=[('overview','Main architecture'),('intake','Input and task specification'),('perception','Perception and quality'),('alignment','Features and temporal correspondence'),('reconstruction','Optional biomechanical reconstruction'),('correction','Local correction optimisation'),('output','Evidence and visualisation'),('experiment','Experimental comparisons')]
write('diagrams.tex',article('Architecture diagrams','\n'.join((r'\clearpage' if i else '')+'\n'+r'\section*{'+title+'}\n'+r'\begin{center}\input{figures/'+name+r'}\end{center}' for i,(name,title) in enumerate(figure_titles))))
write('thesis.tex',r'''
\documentclass[11pt,a4paper,oneside]{report}
\input{preamble}
\hypersetup{pdftitle={Biomechanically Informed and Explainable Human Pose Estimation Using Computer Vision},pdfauthor={Nikodem Panknin}}
\begin{document}
\begin{titlepage}\centering
{\Large Collegium Da Vinci\par}\vspace{6mm}
{\large Computer Science\par}\vspace{18mm}
{\large Nikodem Panknin\par}\vspace{15mm}
{\LARGE\bfseries Biomechanically Informed and Explainable Human Pose Estimation Using Computer Vision\par}\vspace{10mm}
{\Large Biomechanicznie i wyjaśnialnie wspomagana estymacja pozy człowieka z wykorzystaniem wizji komputerowej\par}\vspace{16mm}
{\large Master's thesis\par}\vspace{7mm}
{Supervisor: [to be completed]\par}
\vfill
{\small Pre-experimental manuscript: problem, literature, proposed method and evaluation protocol.\par}\vspace{10mm}
{Poznań, 2026\par}
\end{titlepage}
\pagenumbering{roman}
\chapter*{Abstract}\input{chapters/abstract-en}
\clearpage\selectlanguage{polish}\chapter*{Streszczenie}\input{chapters/abstract-pl}\selectlanguage{english}
\tableofcontents\clearpage
\pagenumbering{arabic}
\chapter{Introduction}\input{chapters/introduction}
\chapter{Problem formulation}\input{chapters/problem}
\chapter{Literature review}\input{chapters/literature}
\chapter{Solution architecture}\input{chapters/architecture}
\chapter{Evaluation protocol}\input{chapters/evaluation}
\clearpage\addcontentsline{toc}{chapter}{Bibliography}\input{bibliography}
\end{document}
''')
print('Prepared wrappers, 24-source bibliography and 8 exact diagrams.')
