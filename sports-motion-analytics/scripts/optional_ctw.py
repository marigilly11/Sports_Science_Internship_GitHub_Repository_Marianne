"""Optional educational multivariate CTW-inspired alignment demo.

The original semester CTW analyses are not exactly reproducible using this
standalone example. This uses iterative CCA + unconstrained DTW on normalized
feature sequences and illustrates the algorithmic principle only.
"""
import argparse
import numpy as np
from scipy.spatial.distance import cdist
from sklearn.cross_decomposition import CCA


def _dtw_path(a, b):
    cost = cdist(a,b,metric='euclidean')
    n,m=cost.shape
    acc=np.full((n+1,m+1),np.inf)
    acc[0,0]=0
    for i in range(1,n+1):
        for j in range(1,m+1):
            acc[i,j]=cost[i-1,j-1]+min(acc[i-1,j],acc[i,j-1],acc[i-1,j-1])
    i,j=n,m; path=[]
    while i>0 and j>0:
        path.append((i-1,j-1))
        steps=[(acc[i-1,j-1],i-1,j-1),(acc[i-1,j],i-1,j),(acc[i,j-1],i,j-1)]
        _,i,j=min(steps,key=lambda r:r[0])
    return np.array(path[::-1]),float(acc[n,m]/len(path))


def align(a,b,iterations=4):
    """Iteratively update CCA projection using temporally paired observations."""
    a=np.asarray(a,float); b=np.asarray(b,float)
    if a.ndim!=2 or b.ndim!=2 or a.shape[1]!=b.shape[1]:
        raise ValueError('Input arrays must both have shape [time, features].')
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('Impute tracking gaps before using this demo.')
    aa=(a-a.mean(0))/(a.std(0)+1e-8)
    bb=(b-b.mean(0))/(b.std(0)+1e-8)
    path,_=_dtw_path(aa,bb)
    n_components=min(a.shape[1],b.shape[1],3)
    for _ in range(iterations):
        cca=CCA(n_components=n_components,max_iter=1000)
        cca.fit(aa[path[:,0]],bb[path[:,1]])
        a_proj,b_proj=cca.transform(aa,bb)
        path,cost=_dtw_path(a_proj,b_proj)
    return path,cost


def main():
    p=argparse.ArgumentParser(); p.add_argument('a'); p.add_argument('b')
    args=p.parse_args()
    a=np.load(args.a); b=np.load(args.b)
    path,cost=align(a,b)
    print(f'Experimental transformed-space normalized alignment cost: {cost:.5f}; pairs: {len(path)}')
    print('This value is not an FMS grade and does not recreate the archived CTW experiment.')

if __name__=='__main__': main()
