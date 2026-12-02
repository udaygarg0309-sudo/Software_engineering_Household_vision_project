import cv2
def draw(frame,objects,hands,events,activity,timestamp):
 for o in objects:
  x1,y1,x2,y2=map(int,o['bbox']);cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2);cv2.putText(frame,f"{o['class']} #{o['track_id']} {o['confidence']:.2f}",(x1,max(16,y1-5)),0,.45,(0,255,0),1)
 for h in hands:
  for x,y,*_ in h['landmarks']: cv2.circle(frame,(int(x),int(y)),2,(255,0,255),-1)
  x,y=map(int,h['wrist']);cv2.putText(frame,h['hand_id'],(x,y),0,.5,(255,0,255),1)
 text=f"{timestamp:.2f}s | {activity['label']}";cv2.putText(frame,text,(10,25),0,.7,(0,0,255),2)
 return frame
