import cv2
class Renderer:
 def __init__(self,path,fps,w,h):
  self.path=path;path.parent.mkdir(parents=True,exist_ok=True);self.writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),fps,(w,h))
  if not self.writer.isOpened(): raise RuntimeError('Could not open MP4 writer')
 def write(self,frame):self.writer.write(frame)
 def close(self):self.writer.release()
