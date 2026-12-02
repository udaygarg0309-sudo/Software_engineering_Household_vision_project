import cv2
def frames(path, source_fps, sample_fps=0):
    cap=cv2.VideoCapture(str(path)); stride=max(1, round(source_fps/sample_fps)) if sample_fps else 1; i=0
    while True:
        ok, frame=cap.read()
        if not ok: break
        if i % stride == 0: yield i, i/source_fps, frame
        i+=1
    cap.release()
