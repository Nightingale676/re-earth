"""Replace the wooden-sounding footfalls with quiet, soft surface textures."""
import os,wave,numpy as np
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Audio'));sr=22050;rng=np.random.default_rng(917)
for name,duration,smoothing,level in [('StepGrass',.27,9,.12),('StepStone',.22,6,.10),('StepWater',.32,5,.14)]:
 t=np.arange(int(sr*duration))/sr;n=rng.standard_normal(len(t));n=np.convolve(n,np.ones(smoothing)/smoothing,'same');env=(1-np.exp(-t*45))*np.exp(-t*18)*(np.sin(np.pi*t/duration)**2);a=level*n*env
 # No pitched impact oscillator: a soft rustle/scuff rather than a knock.
 pcm=np.int16(np.clip(a,-.9,.9)*32767)
 with wave.open(os.path.join(root,name+'.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(pcm.tobytes())
print('RE_SOFT_STEPS GENERATED')
