import numpy as np
from scipy.signal import sosfilt,butter
def decay(x,fs,hz=500):
 x=sosfilt(butter(4,[hz/2**.5,hz*2**.5],fs=fs,btype='bandpass',output='sos'),x.astype(float))
 en=np.cumsum(x[::-1]**2)[::-1]
 if en[0]==0:return np.nan,0
 d=10*np.log10(en/en[0]+1e-14)
 p=np.where((d<-5)&(d>-25))[0]
 if len(p)<10:return np.nan,0
 return -60/np.polyfit(p/fs,d[p],1)[0],np.corrcoef(p,d[p])[0,1]**2
