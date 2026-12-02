import cv2
def read_metadata(path):
    cap=cv2.VideoCapture(str(path)); fps=cap.get(cv2.CAP_PROP_FPS); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); w=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); cap.release()
    if not fps or not n: raise ValueError(f"Cannot read video: {path}")
    return {"fps":float(fps),"frame_count":n,"width":w,"height":h,"duration_seconds":n/fps}
