class WhisperTranscriber:
 def __init__(self,device='cpu'):self.error=None;self.model=None
 def transcribe(self,path):
  try:
   if self.model is None:
    import whisper;self.model=whisper.load_model('base')
   r=self.model.transcribe(str(path),fp16=False);return {'text':r.get('text','').strip(),'language':r.get('language','unknown')}
  except Exception as e:return {'text':'','language':'unknown','status':f'Whisper unavailable: {e}'}
