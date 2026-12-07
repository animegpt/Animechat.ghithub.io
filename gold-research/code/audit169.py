import sys; sys.path.insert(0,'/home/user/Animechat.ghithub.io/gold-research/code')
import lab, snr168 as S, snr169 as C, numpy as np, pandas as pd
M=lab.Mkt(lab.load_hourly('XAUUSD'))
B=S.tf_bars(M,'1H'); I,LV,RO,_=S.levels(B); ev=C.touches(M,B,I,LV,RO)
BO,BL=S.breakouts(M,'P3'); Tt=S.targets_table(M,BL)
sp=M.spec['spread']
def rep(T,lab_):
    for pn,per in (('disc',lab.DISC),('conf',lab.CONF)):
        X=lab.period(T,per); print(lab_,pn,'n',len(X),'netc',round(X.net1.mean()*1e4,2),'t',round(lab.tstat(X.net1.values),2),'long%',round((X.side==1).mean(),2))
T=C.continuation(M,BO,ev,Tt,0.005); rep(T,'base(fixed)')
# stress: fill requires penetration of one spread
ev2=[(jt,r,l) for (jt,r,l) in ev if (M.l[jt]<=l-sp if r==1 else M.h[jt]>=l+sp)]
T2=C.continuation(M,BO,ev2,Tt,0.005); rep(T2,'penetrate1spread')
T3=T.copy(); T3['net1']=T3.net1-(0.5*sp/T3.ep+0.5*sp/T3.xp); rep(T3,'cost x2')
rep(T[T.side==1],'longs'); rep(T[T.side==-1],'shorts')
T['y']=pd.to_datetime(T.t).dt.year; print((T.groupby('y').net1.agg(['count','mean'])*[1,1e4]).round(1).T.to_string())
print('exit how', T.how.value_counts().to_dict(), 'avg hold h', (T.jx-T.j0).mean())
T.to_parquet('/home/user/lab/cache/snr169_cont1H_X2.parquet')
