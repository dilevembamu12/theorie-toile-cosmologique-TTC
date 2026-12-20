# R04C — Capteurs, quantification et bruit
Références v2 relues R07 2f09b0dba4857f3501e4c215d00879331fb8b333, R13 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c ; R04B d4750efb3126844edb36579c3389c0d144bbdfa3. Exécution conteneur réelle, deux passages concordants. Reprendre le code R04B jusqu'à la définition de winding incluse, remplacer la boucle finale par le code ci-dessous. Les 12 états aller ont winding 0. Distance minimale .014306729289367692, CCI .007153364644683846. Mesures distribuées instantanées idéales de z et v, reconstruction numérique globale, pas de transport physique. Bruit complexe gaussien RMS nominal, même tirage seed 123 pour z et v (corrélé), un seul tirage. Quantification uniforme [-2,2], aucune saturation des données sans bruit (max réel 1.00460955, imag .74603748).
Table M,bits (0=non quantifié), bruit,K,RMS moyen,RMS max ; tous 12/12 winding et classification.
16,0,0,15,.0125192908854,.0226688598957
32,0,0,31,.000215621831557,.000307082404425
64,0,0,33,.000118989520520,.000144262495841
128,0,0,33,.000118989520530,.000144262495106
64,8,0,33,.0186532047191,.0306038762988
64,12,0,33,.00130977835898,.00203020385601
64,16,0,33,.000137909089603,.000180241376789
64,16,.0001,33,.000326055195734,.000443053627136
64,16,.001,33,.00297272997004,.00389148050956
64,16,.01,33,.0296950162815,.0392177674365
Capteurs contigus : conditionnement numérique M=32 K=31 ~6.72e17, M=64 K=33 ~1.83e16 (au-delà de précision fiable), M=128 K=33 ~8.46e11. Pas de reconstruction locale testée. Aliasing possible car état non strictement bande limitée. 32 capteurs minimum parmi essais non quantifiés satisfaisant CCI, 12 bits minimum parmi essais à 64 capteurs sans bruit. Payload 4*M*bits, hors overhead. Pas de CI ni validation physique.
```python
z,v=evolve(z0,v0); print('forward',winding(z))
for M,bits,noise in [(16,0,0),(32,0,0),(64,0,0),(128,0,0),(64,8,0),(64,12,0),(64,16,0),(64,16,.0001),(64,16,.001),(64,16,.01)]:
 j=np.arange(M)*N//M; modes=np.arange(-min(16,(M-1)//2),min(16,(M-1)//2)+1); A=np.exp(2j*np.pi*j[:,None]*modes/N); F=np.exp(2j*np.pi*np.arange(N)[:,None]*modes/N)
 def decode(u):
  y=u[:,j].copy(); r=np.random.default_rng(123); y+=noise*(r.normal(size=y.shape)+1j*r.normal(size=y.shape))/np.sqrt(2)
  if bits:
   q=4/(2**bits-1); y=np.round((np.clip(y.real,-2,2)+2)/q)*q-2+1j*(np.round((np.clip(y.imag,-2,2)+2)/q)*q-2)
  return (y@A.conj()/M)@F.T
 a,p=evolve(decode(z),-decode(v),True); dist=np.sqrt(np.mean(abs(a[:,None]-z0[None,:])**2+abs(p[:,None])**2,axis=-1)); e=dist.diagonal(); print(M,bits,noise,len(modes),e.mean(),e.max(),sum(winding(a)==1),sum(dist.argmin(axis=1)==np.arange(B)))
print('range',max(np.max(abs(u.real)) for u in [z,v]),max(np.max(abs(u.imag)) for u in [z,v]))
print('minsep',np.min(np.where(np.eye(B),np.inf,np.sqrt(np.mean(abs(z0[:,None]-z0[None,:])**2,axis=-1)))))
for M in [32,64,128]:
 modes=np.arange(-min(16,(M-1)//2),min(16,(M-1)//2)+1); A=np.exp(2j*np.pi*np.arange(M)[:,None]*modes/N); s=np.linalg.svd(A/np.sqrt(M),compute_uv=False);print('local',M,s[0]/s[-1])
```
Suite R05 : existence distribuée vs accessibilité causale, capteur local temporel, comparaison état prépartagé et signal nouveau.