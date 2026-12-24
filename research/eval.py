import numpy as np,zipfile,io,json
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
z=zipfile.ZipFile('best.zip')
m=zipfile.ZipFile('meta.zip')
results=[]
for i in ['0020','0166','0171','0178','0212','0769']:
 a=json.loads(m.read('JSON/'+i+'_metadata.json'))['room']
 t=np.array(a['vertices'])[np.array(a['surfs'])-1]
 area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
 pred=.161*a['volume']/(area@np.array(a['absCoeffs'])[:,2])
 vals=[]
 for j in range(1,5):
  fs,y=wavfile.read(io.BytesIO(z.read(f'sh_rirs/{i}_{j}_sh_rirs.wav')))
  x=sosfilt(butter(4,[500/2**.5,500*2**.5],fs=fs,btype='bandpass',output='sos'),y[:,0].astype(float))
  en=np.cumsum(x[::-1]**2)[::-1]
  d=10*np.log10(en/en[0]+1e-14);p=np.where((d<-5)&(d>-25))[0]
  vals.append(-60/np.polyfit(p/fs,d[p],1)[0])
 if not results: print("layout,rough_sabine_s,source1_s,source2_s,source3_s,source4_s",file=open("motus.csv","w"))
 print(i,round(pred,5),*np.round(vals,5),file=open("motus.csv","a"),sep=",")
 print(i,round(pred,3),np.round(vals,3))
 results.append([pred,np.mean(vals)])
print('mae',abs(np.diff(results)).mean())
