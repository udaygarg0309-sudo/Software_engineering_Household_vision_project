import json,os
class VLMCationError(RuntimeError): pass
class VLMCaptions:
 def __init__(self,backend='fake'): self.backend=backend
 def caption(self,frames):
  if self.backend=='fake': return {'description':'Testing backend: no visual claim generated.','source':'fake_test_backend'}
  if self.backend!='openai-compatible': raise VLMCationError('Unsupported VLM backend')
  key=os.getenv('OPENAI_API_KEY'); base=os.getenv('OPENAI_BASE_URL')
  if not key or not base: raise VLMCationError('OPENAI_API_KEY and OPENAI_BASE_URL are required')
  raise VLMCationError('OpenAI-compatible VLM transport must be enabled with a provider-specific model configuration; no caption was fabricated.')
def parse_response(value):
 data=json.loads(value) if isinstance(value,str) else value
 if not isinstance(data,dict) or not isinstance(data.get('description',''),str): raise ValueError('VLM response requires description')
 return data
