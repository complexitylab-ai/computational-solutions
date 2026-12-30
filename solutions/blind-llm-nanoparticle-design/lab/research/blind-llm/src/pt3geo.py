"""Geometry for the open-representation Pt probe: three shapes of ~310 atoms, symmetry orbits, surface/subsurface, swap pairs.

Orbits: atoms are grouped by an invariant fingerprint, the multiset of distances to all other atoms of the ideal cluster
(rounded to 1e-4 A). Symmetry-equivalent atoms share it; it may merge distinct orbits in rare coincidences (reported as is).
Surface = coordination < 12 (cutoff 1.2 x ideal NN distance); subsurface = coordination 12 with a surface neighbour.
Swap pairs: for every (surface orbit, adjacent subsurface orbit) one representative pair (lowest indices).
"""
import numpy as np
from ase.cluster import Icosahedron, Decahedron, Octahedron
from ase.neighborlist import neighbor_list
A0 = 3.92

def build(shape):
    if shape == "Ih": at = Icosahedron("Pt", noshells=5, latticeconstant=A0)
    elif shape == "Dh": at = Decahedron("Pt", p=4, q=3, r=1, latticeconstant=A0)
    elif shape == "TO": at = Octahedron("Pt", length=8, cutoff=2, latticeconstant=A0)
    at.center(vacuum=10.0); at.pbc = False
    return at

def analyse(shape):
    at = build(shape); pos = at.positions; N = len(at); dnn = A0 / np.sqrt(2)
    i1, j1 = neighbor_list("ij", at, 1.2 * dnn)
    cn = np.bincount(i1, minlength=N); nbrs = [set(j1[i1 == i]) for i in range(N)]
    D = np.linalg.norm(pos[:, None] - pos[None], axis=2)
    fp = [tuple(np.round(np.sort(D[i]), 4)) for i in range(N)]
    keys = {}; orb = np.array([keys.setdefault(f, len(keys)) for f in fp])
    surf = cn < 12
    sub = (~surf) & np.array([any(surf[j] for j in nbrs[i]) for i in range(N)])
    # depth layer: 0 surface, 1 subsurface, 2 deeper
    layer = np.where(surf, 0, np.where(sub, 1, 2))
    NO = orb.max() + 1
    o_layer = np.array([layer[orb == o][0] for o in range(NO)]); o_cn = np.array([cn[orb == o][0] for o in range(NO)])
    o_size = np.bincount(orb); o_rad = np.array([np.linalg.norm(pos[orb == o][0] - pos.mean(0)) for o in range(NO)])
    pairs = {}
    for o in np.flatnonzero(o_layer == 0):
        for s in sorted(np.flatnonzero(orb == o)):
            for j in sorted(nbrs[s]):
                if layer[j] == 1 and (o, orb[j]) not in pairs: pairs[(int(o), int(orb[j]))] = (int(s), int(j))
    surf_pairs = np.array([(a, b) for a in np.flatnonzero(surf) for b in nbrs[a] if surf[b] and a < b])
    return dict(atoms=at, N=N, orb=orb, NO=NO, o_layer=o_layer, o_cn=o_cn, o_size=o_size, o_rad=o_rad, surf=surf, layer=layer,
                nbrs=nbrs, pairs=pairs, surf_pairs=surf_pairs, cn=cn)

if __name__ == "__main__":
    for sh in ["Ih", "Dh", "TO"]:
        g = analyse(sh)
        ns = g["surf"].sum()
        print(f"{sh}: N={g['N']} orbits={g['NO']} (surface {np.sum(g['o_layer']==0)}, subsurface {np.sum(g['o_layer']==1)}, deeper {np.sum(g['o_layer']==2)})"
              f" surface atoms {ns} ({ns/g['N']*100:.0f}%), swap pairs {len(g['pairs'])}")
        print("   surface orbit sizes/CN:", sorted(zip(g['o_size'][g['o_layer']==0].tolist(), g['o_cn'][g['o_layer']==0].tolist()), reverse=True))
