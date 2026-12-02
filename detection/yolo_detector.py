"""YOLO/YOLO-World adapter with explicit model diagnostics."""
from pathlib import Path
class YOLODetector:
 def __init__(self, weights, device='auto', confidence=.35, classes=None, detector='yolo', world_prompts=None):
  self.error=None;self.model=None;self.detector=detector;self.calls=0;self.failures=0;self.classes=set(classes or []);self.weights=str(weights);self.world_prompts=world_prompts or []
  try:
   from ultralytics import YOLO
   if detector=='yolo-world':
    try:
     from ultralytics import YOLOWorld
    except ImportError as exc: raise RuntimeError('installed ultralytics has no YOLOWorld; upgrade ultralytics>=8.3') from exc
    if not self.world_prompts: raise ValueError('YOLO-World requires object prompts')
    self.model=YOLOWorld(self.weights or 'yolov8s-worldv2.pt');self.model.set_classes(self.world_prompts);self.classes=set(self.world_prompts)
   else:
    if not Path(self.weights).is_file(): raise FileNotFoundError('YOLO weights not found: '+self.weights)
    self.model=YOLO(self.weights)
   self.device=None if device=='auto' else device;self.confidence=confidence
  except Exception as e:
   self.model=None
   self.error='YOLO initialization failed: '+str(e)
 def detect(self, frame):
  self.calls+=1
  if self.model is None:return []
  try:
   result=self.model(frame,conf=self.confidence,device=self.device,verbose=False)[0];names=result.names;out=[]
   for b in result.boxes:
    class_id=int(b.cls[0]);label=str(names[class_id])
    if self.classes and label not in self.classes:continue
    out.append({'class':label,'class_id':class_id,'confidence':float(b.conf[0]),'bbox':[float(x) for x in b.xyxy[0].tolist()],'detector':self.detector})
   return out
  except Exception as e:self.failures+=1;self.error=f'YOLO inference failure at call {self.calls}: {e}';return []
