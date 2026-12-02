import math
class MotionAnalyzer:
 def __init__(self, alpha=.4, static=3, active=15): self.alpha,self.static,self.active,self.last,self.ema=alpha,static,active,{},{}
 def update(self,hands):
  result={}
  for hand in hands:
   key=hand['hand_id']; p=hand['wrist']; raw=math.dist(p,self.last[key]) if key in self.last else 0.; smoothed=self.alpha*raw+(1-self.alpha)*self.ema.get(key,raw); self.last[key]=p; self.ema[key]=smoothed
   result[key]={'speed':smoothed,'state':'STATIC' if smoothed<self.static else ('ACTIVE' if smoothed>=self.active else 'MOVING')}
  return result
