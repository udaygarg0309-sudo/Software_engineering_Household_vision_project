"""MediaPipe Hands adapter compatible with the legacy Solutions API."""
import math

class HandDetector:
 def __init__(self, min_conf=.5, max_num_hands=2):
  self.previous={}; self.error=None; self.hands=None
  try:
   import mediapipe as mp
   solutions=getattr(mp,'solutions',None)
   if solutions is None:
    from mediapipe.python import solutions
   self.hands=solutions.hands.Hands(static_image_mode=False,max_num_hands=max_num_hands,min_detection_confidence=min_conf,min_tracking_confidence=min_conf)
  except Exception as e:
   self.error='MediaPipe Hands unavailable. Install the supported Google Solutions build (`pip install mediapipe==0.10.20`): '+str(e)
 def detect(self, frame, frame_id, timestamp):
  if self.hands is None: return []
  import cv2
  result=self.hands.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)); h,w=frame.shape[:2]; output=[]
  if not result.multi_hand_landmarks or not result.multi_handedness: return output
  for lm, handed in zip(result.multi_hand_landmarks,result.multi_handedness):
   classification=handed.classification[0]; label=classification.label.lower(); points=[[float(p.x*w),float(p.y*h),float(p.z)] for p in lm.landmark]; wrist=points[0][:2]; hand_id=label; other='left' if hand_id=='right' else 'right'
   if hand_id in self.previous and math.dist(wrist,self.previous[hand_id])>max(w,h)*.45 and other in self.previous and math.dist(wrist,self.previous[other])<math.dist(wrist,self.previous[hand_id]): hand_id=other
   self.previous[hand_id]=wrist; xs=[p[0] for p in points]; ys=[p[1] for p in points]
   output.append({'hand_id':hand_id,'detected_handedness':label,'hand_confidence':float(classification.score),'landmarks':points,'wrist':wrist,'fingertips':[points[i][:2] for i in (4,8,12,16,20)],'bbox':[min(xs),min(ys),max(xs),max(ys)],'visible':True,'frame_id':frame_id,'timestamp':timestamp})
  return output
 def close(self):
  if self.hands is not None: self.hands.close()
