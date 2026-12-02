import cv2, numpy as np
def complexity(frame): return float(cv2.Laplacian(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var())
def motion(previous, current):
 if previous is None:return 0.
 return float(np.mean(cv2.absdiff(cv2.resize(previous,(160,90)),cv2.resize(current,(160,90)))))
def color_variance(frame): return float(np.var(cv2.resize(frame,(50,50)).reshape(-1,3),axis=0).mean())
