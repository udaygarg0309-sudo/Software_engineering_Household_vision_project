"""Hand-object association for manipulable objects only."""
from interaction.geometric_heuristics import assess
from interaction.interaction_states import temporal_state
class FusionEngine:
 def __init__(self,thresholds):
  self.thresholds=thresholds; self.memory={}
  self.excluded=set(thresholds.get('excluded_manipulation_classes',['person','dining table','table','countertop','floor','wall']))
  self.max_area_fraction=float(thresholds.get('max_manipulation_area_fraction',.35))
 def _candidate(self,obj,frame_area):
  if obj['class'].lower() in self.excluded:return False
  x1,y1,x2,y2=obj['bbox']; return max(0,x2-x1)*max(0,y2-y1) <= frame_area*self.max_area_fraction
 def fuse(self,hands,objects,motion,frame_area):
  events=[]; live=set()
  for hand in hands:
   for obj in objects:
    if not self._candidate(obj,frame_area): continue
    a=assess(hand,obj,self.thresholds); key=(hand['hand_id'],obj['track_id'])
    if a['state']=='NO_INTERACTION': self.memory.pop(key,None); continue
    n=self.memory.get(key,0)+1; self.memory[key]=n; live.add(key); a.update({'hand_id':hand['hand_id'],'object_id':obj['track_id'],'object_class':obj['class'],'state':temporal_state(a,motion.get(hand['hand_id'],{}),n)}); events.append(a)
  for k in list(self.memory):
   if k not in live: self.memory.pop(k,None)
  return events
