from core import iou
class ObjectTracker:
 def __init__(self, threshold=.35, max_age=20): self.threshold,self.max_age,self.next_id,self.tracks=threshold,max_age,1,{}
 def update(self, detections):
  unmatched=set(self.tracks)
  for d in detections:
   candidates=[(iou(d['bbox'],t['bbox']),tid) for tid,t in self.tracks.items() if t['class']==d['class']]
   score,tid=max(candidates,default=(0,None))
   if score>=self.threshold: d['track_id']=tid; unmatched.discard(tid)
   else: d['track_id']=self.next_id; self.next_id+=1
   self.tracks[d['track_id']]={**d,'age':0}
  for tid in list(unmatched):
   self.tracks[tid]['age']+=1
   if self.tracks[tid]['age']>self.max_age: del self.tracks[tid]
  return detections
