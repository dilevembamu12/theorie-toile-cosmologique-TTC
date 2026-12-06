import numpy as np

def energy_gradient(q, edges, p, a, b, c):
    g,t,h=np.asarray(q,dtype=float)
    al,be,la,v,w=np.asarray(p).T
    E=np.sum(al/4*(g*g-v*v)**2+be/2*(t-w)**2+la*t*g*g)
    d=np.array([al*g*(g*g-v*v)+2*la*t*g,be*(t-w)+la*g*g,np.zeros_like(g)])
    for i,j in edges:
        dg=g[i]-g[j]; dt=t[i]-t[j]; dh=h[i]-h[j]
        z=1-np.cos(dh); s=c*g[i]**2*g[j]**2*np.sin(dh)
        E+=a/2*dg**2+b/2*dt**2+c*g[i]**2*g[j]**2*z
        d[0,i]+=a*dg+2*c*g[i]*g[j]**2*z
        d[0,j]+=-a*dg+2*c*g[j]*g[i]**2*z
        d[1,i]+=b*dt; d[1,j]-=b*dt
        d[2,i]+=s; d[2,j]-=s
    return float(E),d

def step(q,edges,p,a,b,c,dt=1.):
    E,d=energy_gradient(q,edges,p,a,b,c); norm=float(np.sum(d*d))
    for _ in range(60):
        z=q-dt*d; F,_=energy_gradient(z,edges,p,a,b,c)
        if np.isfinite(F) and F<=E-1e-4*dt*norm:
            return z,F,dt
        dt*=.5
    raise RuntimeError('line search failed')
