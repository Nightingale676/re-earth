"""Generate original small mono game sounds without external assets."""
import os,wave,math,numpy as np
P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/Audio'));os.makedirs(P,exist_ok=True);SR=22050
rng=np.random.default_rng(2050)
def noise(n,smooth=1):
 a=rng.standard_normal(n)
 if smooth>1:a=np.convolve(a,np.ones(smooth)/smooth,mode='same')
 return a

def write(name,a):
 a=np.asarray(a,dtype=float);a=np.nan_to_num(a);a=np.tanh(a);a=np.clip(a,-.88,.88);pcm=np.int16(a*32767)
 with wave.open(os.path.join(P,name+'.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
for name,duration in [('StepGrass',.23),('StepStone',.18),('StepWater',.28),('Land',.26)]:
 n=int(SR*duration);t=np.arange(n)/SR;env=(1-np.exp(-t*180))*np.exp(-t*(24 if name!='StepWater' else 14));thump=np.sin(2*np.pi*(85*t-30*t*t))*env
 if name=='StepGrass':a=.35*thump+.35*noise(n,7)*env+.08*noise(n)*np.exp(-((t-.055)/.025)**2)
 elif name=='StepStone':a=.55*thump+.18*noise(n,3)*env+.13*np.sin(2*np.pi*420*t)*np.exp(-t*65)
 elif name=='StepWater':a=.15*thump+.65*noise(n,4)*env+.12*np.sin(2*np.pi*(850*t+140*t*t))*np.exp(-t*17)
 else:a=.62*thump+.26*noise(n,9)*env
 a*=np.minimum(1,(duration-t)*90);write(name,a)
t=np.arange(int(SR*.1))/SR;write('Interact',.25*noise(len(t),4)*np.exp(-t*65)+.12*np.sin(2*np.pi*650*t)*np.exp(-t*80))
t=np.arange(int(SR*.95))/SR;a=np.zeros_like(t)
for offset,freq in [(0,523.25),(.11,659.25),(.22,783.99)]:
 u=t-offset;env=np.where(u>=0,(1-np.exp(-np.maximum(u,0)*140))*np.exp(-np.maximum(u,0)*5),0);a+=.13*(np.sin(2*np.pi*freq*u)+.18*np.sin(2*np.pi*freq*2.01*u))*env
write('Success',a*np.minimum(1,(.95-t)*50))
for name,duration in [('WaterLoop',6),('ForestLoop',10),('WindLoop',8),('MachineLoop',4)]:
 n=SR*duration;t=np.arange(n)/SR
 if name=='WaterLoop':
  a=.20*noise(n,6)+.06*noise(n,40)
  for k in range(26):
   at=rng.uniform(0,duration);u=t-at;env=np.exp(-((u-.035)/.045)**2);a+=.02*np.sin(2*np.pi*(rng.uniform(350,750)*u+300*u*u))*env
 elif name=='ForestLoop':
  a=.012*noise(n,30)
  for at in [1.2,1.48,3.8,4.05,6.6,7.0,8.6]:
   u=t-at;env=np.exp(-((u-.065)/.040)**2);freq=rng.uniform(2100,3300);a+=.065*np.sin(2*np.pi*(freq*u+1800*u*u)+.8*np.sin(2*np.pi*32*u))*env
 elif name=='WindLoop':a=(.06*noise(n,65)+.015*noise(n,10))*(.65+.2*np.sin(2*np.pi*t/duration)+.1*np.sin(4*np.pi*t/duration))
 else:a=.045*np.sin(2*np.pi*72*t)+.018*np.sin(2*np.pi*144*t)+.012*np.sin(2*np.pi*216*t)+.022*noise(n,12)
 # Crossfade the seam into a clean continuous loop.
 fade=int(.12*SR);blend=np.linspace(0,1,fade);tail=a[-fade:].copy();head=a[:fade].copy();a[:fade]=head*blend+tail*(1-blend);a=a[:-fade]
 write(name,a)
with open(os.path.join(P,'README.md'),'w') as f:f.write('Original procedural mono 22.05 kHz sound placeholders for Project RE:Earth. Regenerate with Scripts/generate_game_audio.py using Blender Python/NumPy. No external recordings.\n')
print('RE_AUDIO_GENERATED',P)


# Keep the revised soft footfalls when regenerating all placeholders.
import runpy
runpy.run_path(os.path.join(os.path.dirname(__file__),'soften_footsteps.py'))
