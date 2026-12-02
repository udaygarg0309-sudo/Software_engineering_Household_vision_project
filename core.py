"""Shared, dependency-light contracts for the household pipeline."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any
import json, logging

LOG = logging.getLogger("household")
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov"}

def jsonable(value: Any) -> Any:
    if hasattr(value, "tolist"): return value.tolist()
    if isinstance(value, Path): return str(value)
    if isinstance(value, dict): return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [jsonable(v) for v in value]
    return value

def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(value), indent=2), encoding="utf-8")

def center(box): return ((box[0]+box[2])/2, (box[1]+box[3])/2)
def point_box_distance(point, box):
    x, y = point; return ((max(box[0]-x, 0, x-box[2]))**2 + (max(box[1]-y, 0, y-box[3]))**2) ** .5
def iou(a, b):
    x1,y1,x2,y2=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1); union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union else 0.
