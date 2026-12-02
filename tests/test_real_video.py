"""Opt-in real-model regression test; never fabricates detections."""
from pathlib import Path
import importlib.util, pytest

ROOT=Path(__file__).resolve().parents[1]
@pytest.mark.skipif(not (ROOT/'inputs'/'cleaning_test.mp4').exists(),reason='real test video absent')
@pytest.mark.skipif(importlib.util.find_spec('cv2') is None or importlib.util.find_spec('ultralytics') is None,reason='real CV dependencies absent')
def test_real_yolo_video_frame():
 from ingestion.video_metadata import read_metadata
 from ingestion.frame_extractor import frames
 from detection.yolo_detector import YOLODetector
 weights=ROOT.parent/'hoi-recognition-pipeline'/'yolov8n.pt'
 assert weights.exists()
 metadata=read_metadata(ROOT/'inputs'/'cleaning_test.mp4'); frame_id,ts,frame=next(frames(ROOT/'inputs'/'cleaning_test.mp4',metadata['fps'],1))
 detector=YOLODetector(weights,device='cpu',classes=['person','bottle','cup','bowl','chair','dining table','sink'])
 assert detector.error is None
 detections=detector.detect(frame)
 assert detector.calls==1 and detector.failures==0
 assert all(len(item['bbox'])==4 and item['confidence']>=0 for item in detections)
