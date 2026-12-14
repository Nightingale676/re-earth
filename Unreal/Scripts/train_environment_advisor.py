"""Train compact CART policies from synthetic, labelled repair scenarios.
Training uses NumPy only. Runtime inference is exported into ordinary Blueprint.
This is supervised imitation of an authored hint policy, not a language model.
"""
import numpy as np,json,os
P=os.path.abspath(os.path.join(os.path.dirname(__file__),'../SourceArt/AI'));rng=np.random.default_rng(20261214)
WATER_FEATURES=['FloodDone','DrainInspected','DrainCleared','Outlet','StoredLitres','CourtyardLitres','StreetLitres','PumpPowerAvailable']
GRID_FEATURES=['IsComplete','Diagnosed','GridConnected','WiringCorrect','LoadPump','LoadCold','LoadLamps','BatteryKWh','Cloudy','FoodTemperature']
WATER_HINTS=[
 'Water restored. Rainwater is retained for irrigation.\nCheck POWER or HABITAT on the minimap for the next repair.',
 'Inspect the blocked intake before changing the outlets.\nUnderstanding the fault comes before choosing a route.',
 'The intake is blocked. Clear its debris before routing water.\nA clear channel lets the valves control the flow.',
 'The street outlet sends floodwater towards the shops.\nClose it and investigate the wetland route instead.',
 'Water is reaching the shops. Use the wetland outlet to\nrelieve the street; watch the street volume fall.',
 'The stepwell is nearly full. Stop the storage pump before\n16,000 L: overflow returns to the street.',
 'The storage pump has no power. Restore the microgrid and\nenable its irrigation feeder before trying the pump.',
 'Retain at least 6,000 L for irrigation. Investigate the\npowered storage pump; watch the stepwell level rise.',
 'Water is trapped in the courtyard. Investigate the wetland\noutlet: it drains without electricity and protects shops.',
 'A route is open. Watch courtyard, street and storage levels.\nKeep the shops dry and retain 6,000 L for irrigation.'
]
GRID_HINTS=[
 'Inspect the main breaker to diagnose the microgrid first.\nThen follow the labelled safe path through the selectors.',
 'The wiring path is incomplete. Trace solar > charger >\nbattery > fused bus using the three labelled selectors.',
 'The wiring path is ready. Return to the main breaker to\nenergize the bus, then choose the essential services.',
 'Battery reserve is under pressure with access lights on.\nShed the lamps so food storage and irrigation can continue.',
 'The cold-store feeder is off. Food needs reliable cooling;\nenable it and watch temperature and battery reserve.',
 'The irrigation feeder is off. Enable it to supply the\nwater-storage pump, while keeping food cooling powered.',
 'All services request 6 kW, but cloud output is only 1.5 kW.\nShed access lights; protect irrigation and food storage.',
 'Reserve is very low during cloud. Keep nonessential lamps\noff and watch recovery when sunlight returns.',
 'Essential feeders are enabled. Watch the cloud front,\nreserve and food temperature; avoid unnecessary lighting.',
 'The grid is commissioned. Keep essential services supplied\nand use the irrigation feeder to support water recovery.'
]
def water_label(x):
 done,inspected,cleared,outlet,stored,court,street,power=x
 if done:return 0
 if outlet==3 and stored>=15000:return 5
 if not inspected:return 1
 if not cleared:return 2
 if outlet==1:return 3
 if street>1000 and outlet!=2:return 4
 if stored<6000:
  if not power:return 6
  if outlet!=3:return 7
 if outlet==0 and court>1000:return 8
 return 9
def grid_label(x):
 done,diag,connected,wiring,pump,cold,lamps,battery,cloud,temp=x
 if done:return 9
 if not diag:return 0
 if not wiring:return 1
 if not connected:return 2
 if lamps and (battery<.15 or cloud):return 3
 if not cold:return 4
 if not pump:return 5
 if lamps:return 6
 if battery<.05 and cloud:return 7
 return 8
def samples(kind,n):
 if kind=='water':
  x=rng.integers(0,2,(n,8)).astype(float);x[:,3]=rng.integers(0,4,n);x[:,4]=rng.uniform(0,16000,n);x[:,5]=rng.uniform(0,120000,n);x[:,6]=rng.uniform(0,20000,n);label=water_label
 else:
  x=rng.integers(0,2,(n,10)).astype(float);x[:,7]=rng.uniform(0,.25,n);x[:,9]=rng.uniform(2,18,n);label=grid_label
 # Most training scenarios are unfinished, to avoid dominating with completion.
 x[:,0]=(rng.random(n)<.08)
 return x,np.array([label(row) for row in x],dtype=int)
def train(x,y,depth=0):
 counts=np.bincount(y,minlength=10);result={'prediction':int(counts.argmax()),'samples':len(y),'confidence':float(counts.max()/len(y))}
 if counts.max()==len(y) or depth>=12 or len(y)<12:return result
 best=None;bestcost=float('inf');n=len(y)
 for f in range(x.shape[1]):
  order=np.argsort(x[:,f],kind='stable');vals=x[order,f];one=np.eye(10)[y[order]];left=np.cumsum(one,axis=0)[:-1];right=counts-left;nl=np.arange(1,n);nr=n-nl;cost=nl-(left*left).sum(1)/nl+nr-(right*right).sum(1)/nr;valid=(vals[:-1]<vals[1:])&(nl>=4)&(nr>=4);cost[~valid]=np.inf;i=int(cost.argmin())
  if cost[i]<bestcost:bestcost=float(cost[i]);best=(f,float((vals[i]+vals[i+1])/2))
 if best is None:return result
 f,t=best;mask=x[:,f]<=t;result.update(feature=f,threshold=t,left=train(x[mask],y[mask],depth+1),right=train(x[~mask],y[~mask],depth+1));return result
def infer(tree,row):
 while 'feature' in tree:tree=tree['left'] if row[tree['feature']]<=tree['threshold'] else tree['right']
 return tree['prediction']
def size(t):return 1+(size(t['left'])+size(t['right']) if 'feature' in t else 0)
report={'type':'supervised CART classification','training_source':'synthetic scenarios labelled by an authored environmental hint policy','limitations':'Not an LLM; no learned real-world physics; advice applies only to the simplified game simulation. Test accuracy measures agreement with the authored policy, not real-world validity.','seed':20261214,'models':{}}
for kind,features,hints in [('water',WATER_FEATURES,WATER_HINTS),('grid',GRID_FEATURES,GRID_HINTS)]:
 x,y=samples(kind,24000);tree=train(x,y);tx,ty=samples(kind,6000);pred=np.array([infer(tree,row) for row in tx]);accuracy=float(np.mean(pred==ty));assert accuracy>.985,(kind,accuracy);model={'version':1,'kind':kind,'features':features,'hints':hints,'tree':tree};json.dump(model,open(os.path.join(P,kind+'_advisor.json'),'w'),indent=2);report['models'][kind]={'training_samples':len(y),'held_out_samples':len(ty),'held_out_accuracy':accuracy,'tree_nodes':size(tree)}
json.dump(report,open(os.path.join(P,'model-card.json'),'w'),indent=2);print('RE_ADVISOR_TRAIN SUCCESS',json.dumps(report['models']))
