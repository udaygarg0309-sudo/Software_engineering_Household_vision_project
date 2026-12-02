from core import write_json
import json
class Checkpoints:
 def __init__(self,path):self.path=path;self.data=json.loads(path.read_text()) if path.exists() else {'completed_frames':[]}
 def has(self,i):return i in self.data['completed_frames']
 def save(self,i):self.data['completed_frames'].append(i);write_json(self.path,self.data)
