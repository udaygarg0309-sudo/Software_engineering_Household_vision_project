def features(path):
 try:
  import librosa,numpy as np
  y,sr=librosa.load(path,sr=16000);rms=librosa.feature.rms(y=y)[0];tempo,_=librosa.beat.beat_track(y=y,sr=sr)
  return {'tempo_bpm':float(tempo),'audio_energy_mean':float(rms.mean()),'silence_ratio':float((rms<rms.mean()*.2).mean()),'spectral_centroid_mean':float(librosa.feature.spectral_centroid(y=y,sr=sr).mean())}
 except Exception as e:return {'status':f'audio features unavailable: {e}'}
