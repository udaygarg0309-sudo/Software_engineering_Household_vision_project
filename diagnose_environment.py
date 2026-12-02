"""Strict Windows preflight: imports and executes real MediaPipe Hands inference."""
from __future__ import annotations
import importlib.metadata as metadata
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def version(name):
 try: return metadata.version(name)
 except metadata.PackageNotFoundError: return 'NOT INSTALLED'
def main():
 print('Python executable:',sys.executable); print('Python version:',sys.version.split()[0])
 for package in ('numpy','mediapipe','opencv-contrib-python','opencv-python','opencv-python-headless','protobuf','pyarrow','torch','ultralytics'):
  print(f'{package}: {version(package)}')
 conflicts=[x for x in ('opencv-python','opencv-python-headless') if version(x)!='NOT INSTALLED']
 if conflicts: raise SystemExit('OpenCV conflict: uninstall '+', '.join(conflicts)+'; retain opencv-contrib-python only.')
 # Import MediaPipe first. PyArrow's native DLLs otherwise cause Windows to
 # select an incompatible already-loaded dependency for _framework_bindings.
 import mediapipe as mp
 print('MediaPipe import:',mp.__version__)
 try:
  from mediapipe.python import _framework_bindings
  print('MediaPipe native bindings:',_framework_bindings.__file__)
  hands_api=mp.solutions.hands
 except Exception as exc: raise SystemExit('MediaPipe native/Solutions API failure: '+repr(exc)) from exc
 import numpy as np, cv2, pyarrow, torch, ultralytics
 print('OpenCV import:',cv2.__version__); print('PyArrow import:',pyarrow.__version__); print('Torch CUDA:',torch.cuda.is_available()); print('Ultralytics import:',ultralytics.__version__)
 video=ROOT/'inputs'/'cleaning_test.mp4'
 if not video.exists(): raise SystemExit('Test video missing: '+str(video))
 cap=cv2.VideoCapture(str(video)); ok,frame=cap.read();cap.release()
 if not ok: raise SystemExit('OpenCV could not decode first test-video frame')
 detector=hands_api.Hands(static_image_mode=False,max_num_hands=2,min_detection_confidence=.5,min_tracking_confidence=.5)
 try:
  result=detector.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)); count=len(result.multi_hand_landmarks or [])
 finally: detector.close()
 print('Hands inference: OK; first-frame hand detections:',count)
 print('Note: zero hands is valid when the tested frame contains no visible hand.')
if __name__=='__main__': main()
