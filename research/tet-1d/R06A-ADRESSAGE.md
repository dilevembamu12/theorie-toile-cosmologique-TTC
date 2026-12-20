# R06A — Code d'adresse cohérent
R07 et R13 v2 relus intégralement : 2f09b0dba4857f3501e4c215d00879331fb8b333, 64c3021d05b8d5bb10a0b8df5ef1fbbe8f4a608c. TH06 interdit un signal nouveau hors cône causal dans le modèle canonique. CAC abstrait : C DFT unitaire, canal D=diag(exp(i phi)), sortie C†DC. Poids quadratique, non énergie TTC. Pour phases iid gaussiennes variance sigma², poids cible moyen théorique 1/K+(1-1/K)exp(-sigma²). Toutes les colonnes partagent le même poids cible pour une réalisation (matrice circulante), décisions corrélées. 16000 réalisations, 240000 décisions non indépendantes. Code réellement exécuté :
```python
import numpy as np
rng=np.random.default_rng(42)
for K in [4,8,16,32]:
 x=np.arange(K); C=np.exp(2j*np.pi*x[:,None]*x/K)/np.sqrt(K)
 for sigma in [0,.1,.3,1.]:
  phase=rng.normal(0,sigma,(1000,K)); Y=np.einsum('jk,bkl->bjl',C.conj().T,np.exp(1j*phase)[:,:,None]*C[None,:,:]); P=abs(Y)**2; diag=np.diagonal(P,axis1=1,axis2=2); print(K,sigma,diag.mean(),np.max(P*(1-np.eye(K))),np.mean(np.argmax(P,axis=1)==x),np.max(abs(P.sum(axis=1)-1)))
```
K,sigma,poids cible moyen, fuite maximale individuelle, taux argmax, résidu norme:
4 0 1 1.37e-32 1 0
4 .1 .99237833 .02577346 1 6.66e-16
4 .3 .93464326 .22300935 1 6.66e-16
4 1 .53408532 .92993514 .702 6.66e-16
8 0 1 4.83e-31 1 2.22e-16
8 .1 .99107378 .01377441 1 1.11e-15
8 .3 .92361326 .11485257 1 1.55e-15
8 1 .45378295 .74021352 .822 1.67e-15
16 0 1 4.30e-30 1 0
16 .1 .99058820 .00899450 1 1.22e-15
16 .3 .91850149 .06226129 1 2.11e-15
16 1 .40471114 .43468322 .952 2.89e-15
32 0 1 1.06e-29 1 2.22e-16
32 .1 .99044469 .00334185 1 1.89e-15
32 .3 .91650486 .03277724 1 2.89e-15
32 1 .39175805 .20544397 .999 4.22e-15
Argmax correct ne signifie pas concentration parfaite. C† est une opération globale prescrite; aucune adresse spatiale physique, aucun transport ni délai simulé. R06B : récepteurs locaux, canal causal et seuils d'activation. Pas de CI.