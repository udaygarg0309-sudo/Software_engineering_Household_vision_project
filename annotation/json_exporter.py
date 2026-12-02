from core import write_json
from annotation.annotation_schema import validate_frame
def export_frames(path,rows): write_json(path,[validate_frame(x) for x in rows])
def export_json(path,value): write_json(path,value)
