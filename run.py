import numpy as np, json, time
from collections import Counter
from campos import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
N=100
cen=cenarios(); res={}; ex={}
for nome,(q0,qg,obs) in cen.items():
    starts=np.random.default_rng(2026).uniform(-0.3,0.3,size=(N,2))+np.array(q0)
    res[nome]={}
    for met,esc in (('classico',False),('escape',True)):
        runs=[executa(s,qg,obs,esc,seed=5000+i) for i,s in enumerate(starts)]
        ok=[r for r in runs if r['status']=='sucesso']
        # tempo: média de 5 repetições da primeira execução
        ts=[executa(starts[0],qg,obs,esc,5000)['tempo'] for _ in range(5)]
        res[nome][met]=dict(sucesso=len(ok), N=N, status=dict(Counter(r['status'] for r in runs)),
            comp=float(np.mean([r['comp'] for r in ok])) if ok else None,
            comp_sd=float(np.std([r['comp'] for r in ok])) if ok else None,
            iters=float(np.mean([r['iters'] for r in ok])) if ok else None,
            tempo_ms=float(np.mean([r['tempo'] for r in runs])*1000),
            trav=float(np.mean([r['travamentos'] for r in runs])),
            dmin=float(np.mean([r['dmin'] for r in runs])),
            dmin_ok=float(np.mean([r['dmin'] for r in ok])) if ok else None)
        ex[(nome,met)]=runs[0]
    print(nome,json.dumps(res[nome]))
# sensibilidade (beta,m) no cenário C
q0,qg,obs=cen['C']; starts=np.random.default_rng(2026).uniform(-0.3,0.3,size=(N,2))+np.array(q0)
sens={}
for beta in (0.1,0.2,0.3,0.5):
    for m in (30,60,100):
        P2=dict(P,beta=beta,m=m)
        sens[f'{beta}_{m}']=sum(executa(s,qg,obs,True,5000+i,P2)['status']=='sucesso' for i,s in enumerate(starts))
print('sens',sens)
json.dump(dict(res=res,sens=sens),open('resultados.json','w'),indent=1)
# figuras
fig,axs=plt.subplots(3,2,figsize=(8,11))
for i,nome in enumerate('ABC'):
    q0,qg,obs=cen[nome]
    for j,(met,tit) in enumerate((('classico','Clássico'),('escape','Com escape'))):
        ax=axs[i,j]; r=ex[(nome,met)]
        for c,rr in obs: ax.add_patch(plt.Circle(c,rr,color='#9aa0a6'))
        for c,rr in obs: ax.add_patch(plt.Circle(c,rr+P['rho0'],fill=False,ls=':',lw=.5,color='#bbb'))
        t=r['traj']; ax.plot(t[:,0],t[:,1],'-',lw=1.2,color='#1a73e8')
        ax.plot(*q0,'o',color='k'); ax.plot(*qg,'*',ms=12,color='#d93025')
        ax.set_xlim(0,10); ax.set_ylim(0,10); ax.set_aspect('equal')
        ax.set_title(f'Cenário {nome} – {tit} ({r["status"]})',fontsize=9)
plt.tight_layout(); plt.savefig('fig_trajetorias.png',dpi=160)
