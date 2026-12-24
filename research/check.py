import zipfile,io,h5py,csv,numpy as np
from metrics import decay
rows=[]
with zipfile.ZipFile("rooms.zip") as z:
 for name in sorted(z.namelist()):
  if not name.startswith('measurements/') or not name.endswith('.sofa'):continue
  with h5py.File(io.BytesIO(z.read(name))) as f:
   fs=int(f['Data.SamplingRate'][0])
   for j,data in enumerate(f['Data.IR']):
    rt,fit=decay(data[0],fs)
    rows.append([name[13:-5],j+1,rt,fit])
with open('ok5.csv','w') as out:
 w=csv.writer(out);w.writerow(['space','measurement','T20_500Hz_s','fit_R2']);w.writerows(rows)
rooms={k:[t for n,j,t,r in rows if n==k] for k in sorted(set(r[0] for r in rows))}
errs=[]
for k,ts in rooms.items():
 if len(ts)<2: continue
 other=np.median([np.median(v) for n,v in rooms.items() if k!=n])
 errs.append([np.mean(np.abs(np.array(ts[1:])-x)) for x in (other,ts[0])])
print('spaces, measurements, tested spaces, test count, min fit',len(rooms),len(rows),len(errs),len(rows)-len(rooms),min(r[3] for r in rows))
print('mae',np.mean(errs,axis=0),'wins',sum(a>b for a,b in errs))
print('range',np.min([r[2] for r in rows]),np.max([r[2] for r in rows]))
