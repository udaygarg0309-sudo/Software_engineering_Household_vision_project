from annotation.annotation_schema import validate_frame
def validate_run(rows):
 for r in rows:validate_frame(r)
 return True
