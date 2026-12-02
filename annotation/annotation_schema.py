def validate_frame(row):
 required={'video_id':str,'frame_id':int,'timestamp':(int,float),'objects':list,'hands':list,'interactions':list,'activity':dict}
 for k,t in required.items():
  if k not in row or not isinstance(row[k],t): raise ValueError(f'invalid frame annotation {k}')
 for h in row['hands']:
  if h.get('visible') and len(h.get('landmarks',[]))!=21: raise ValueError('visible hands require 21 landmarks')
  if h.get('visible') and not isinstance(h.get('hand_confidence',0), (int,float)): raise ValueError('hand_confidence must be numeric')
 for obj in row['objects']:
  if not {'track_id','class','class_id','confidence','bbox'}.issubset(obj): raise ValueError('object detection lacks required fields')
  if len(obj['bbox']) != 4: raise ValueError('object bbox must have four coordinates')
 return row
