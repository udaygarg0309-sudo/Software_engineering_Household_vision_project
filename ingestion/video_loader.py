from pathlib import Path
from core import VIDEO_EXTENSIONS
def input_videos(path, batch=False):
    p=Path(path)
    if p.is_file():
        if p.suffix.lower() not in VIDEO_EXTENSIONS: raise ValueError("input must be MP4, AVI, or MOV")
        return [p]
    if not batch: raise ValueError("directory input requires --batch")
    return sorted(x for x in p.iterdir() if x.suffix.lower() in VIDEO_EXTENSIONS)
