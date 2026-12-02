import numpy as np
class ClipClassifier:
 def __init__(self, prompts, device='auto'):
  self.prompts=prompts; self.error=None; self.model=None
  try:
   import torch
   from transformers import CLIPModel,CLIPProcessor
   self.torch=torch; self.device='cuda' if device=='auto' and torch.cuda.is_available() else ('cpu' if device=='auto' else device)
   self.model=CLIPModel.from_pretrained('openai/clip-vit-base-patch32').to(self.device).eval(); self.processor=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
   inp=self.processor(text=list(prompts.values()),return_tensors='pt',padding=True); inp={k:v.to(self.device) for k,v in inp.items()}; self.text=self.model.get_text_features(**inp); self.text=self.text/self.text.norm(dim=-1,keepdim=True)
  except Exception as e: self.error=f'CLIP unavailable: {e}'
 def classify(self, bgr):
  if not self.model: return {'label':'UNCLASSIFIED','confidence':0.,'embedding':None,'status':self.error}
  from PIL import Image
  import cv2
  im=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)); inp=self.processor(images=im,return_tensors='pt'); inp={k:v.to(self.device) for k,v in inp.items()}
  with self.torch.no_grad():
   emb=self.model.get_image_features(**inp); emb=emb/emb.norm(dim=-1,keepdim=True); probs=(100*emb@self.text.T).softmax(-1)[0].cpu().numpy(); ix=int(probs.argmax())
  return {'label':list(self.prompts)[ix],'confidence':float(probs[ix]),'embedding':emb[0].cpu().numpy().tolist(),'status':'ok'}
