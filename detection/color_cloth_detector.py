"""Conservative HSV candidate detector for clearly visible yellow cloth.

This is a pixel-based visual cue, not a trained object-model claim. Results are
exported as ``yellow_cloth_candidate`` with provenance so downstream activity
rules can require hand motion and temporal persistence before inference.
"""
import cv2
from core import iou

class YellowClothCandidateDetector:
 def __init__(self,min_area_fraction=.003): self.min_area_fraction=min_area_fraction
 def detect(self,frame):
  height,width=frame.shape[:2]; hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
  # Yellow fabric under indoor lighting; reject pale floor/table pixels.
  mask=cv2.inRange(hsv,(18,90,85),(42,255,255)); mask[:int(height*.35),:]=0
  mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
  mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
  contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); result=[]
  for contour in contours:
   area=cv2.contourArea(contour)
   if area < width*height*self.min_area_fraction: continue
   x,y,w,h=cv2.boundingRect(contour); fraction=area/(width*height)
   if fraction>.40: continue
   result.append({'class':'yellow_cloth_candidate','class_id':-1,'confidence':round(min(.95,.45+fraction*8),3),'bbox':[float(x),float(y),float(x+w),float(y+h)],'detector':'hsv_color_heuristic','evidence':'contiguous high-saturation yellow region; semantic cloth identity is inferred'})
  # Fragmented folds can form nested yellow contours. Retain the strongest
  # non-overlapping region so one cloth does not become multiple associations.
  kept=[]
  for candidate in sorted(result,key=lambda item:item['confidence'],reverse=True):
   if all(iou(candidate['bbox'],old['bbox']) < .15 for old in kept): kept.append(candidate)
  return kept
