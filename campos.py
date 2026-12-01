"""Campos potenciais: método clássico x variante com escape (estagnação + perturbação aleatória)."""
import numpy as np, time, json

P = dict(ka=1.0, eta=2.0, rho0=1.5, alpha=0.05, eps_g=0.1, eps_F=1e-3,
         Kmax=3000, W=20, eps_s=0.3, beta=0.3, m=60)

def U_dist(q, obs):
    """menor distância à superfície dos obstáculos (negativa = colisão)"""
    return min(np.linalg.norm(q - c) - r for c, r in obs)

def forca(q, qg, obs, p=P):
    f = -p['ka'] * (q - qg)
    for c, r in obs:
        v = q - c; n = np.linalg.norm(v); d = n - r
        if d < p['rho0']:
            d = max(d, 1e-3)
            f = f + p['eta'] * (1/d - 1/p['rho0']) * (1/d**2) * (v / n)
    return f

def executa(q0, qg, obs, escape, seed, p=P):
    rng = np.random.default_rng(seed)
    q = np.array(q0, float); qg = np.array(qg, float)
    traj = [q.copy()]; pert = 0; ntrav = 0; dmin = U_dist(q, obs)
    t0 = time.perf_counter()
    status = 'iter_max'
    for k in range(p['Kmax']):
        if np.linalg.norm(q - qg) < p['eps_g']:
            status = 'sucesso'; break
        if pert > 0:
            for _ in range(10):  # descarta passos aleatórios que levariam a colisão
                u = rng.normal(size=2); u /= np.linalg.norm(u)
                qn = q + p['beta'] * u
                if U_dist(qn, obs) > 0.05: q = qn; break
            pert -= 1
        else:
            F = forca(q, qg, obs, p); nF = np.linalg.norm(F)
            stag = (len(traj) > p['W'] and
                    np.linalg.norm(q - traj[-p['W']]) < p['eps_s']) or nF < p['eps_F']
            if stag:
                if escape:
                    ntrav += 1; pert = p['m']; continue
                status = 'travado'; break
            q = q + p['alpha'] * F / nF
        traj.append(q.copy())
        d = U_dist(q, obs); dmin = min(dmin, d)
        if d <= 0:
            status = 'colisao'; break
    t = time.perf_counter() - t0
    traj = np.array(traj)
    comp = float(np.sum(np.linalg.norm(np.diff(traj, axis=0), axis=1)))
    return dict(status=status, iters=len(traj)-1, comp=comp, tempo=t, travamentos=ntrav,
                dmin=float(dmin), traj=traj)

def u_shape(cx, cy, w=4.0, h=3.0, r=0.35, aberto='baixo'):
    """U formado por círculos: fundo e duas paredes. Abertura voltada para o robô (baixo/esquerda)."""
    pts = []
    n = int(w/(r*1.2))+1
    # fundo (lado do destino) e paredes laterais abrindo para o lado do robô
    for x in np.linspace(cx-w/2, cx+w/2, n): pts.append((x, cy+h/2))
    for y in np.linspace(cy-h/2, cy+h/2, int(h/(r*1.2))+1):
        pts.append((cx-w/2, y)); pts.append((cx+w/2, y))
    return [(np.array(pt), r) for pt in pts]

def cenarios():
    qg = (9.0, 9.0); q0 = (1.0, 1.0)
    A = [((3,2.5),.6),((5,4.2),.7),((7.5,3),.6),((3.2,6.5),.7),((6.8,6.2),.6),((2,8.5),.5),((8.5,6.0),.5),((5.5,8.5),.5)]
    A = [(np.array(c, float), r) for c, r in A]
    # B: corredor — duas fileiras de círculos com folga de ~1,0 entre as paredes, na diagonal de q0 a qg
    B = []
    for t in np.linspace(2.5, 7.5, 6):
        B.append((np.array([t-0.8, t+0.8]), 0.6)); B.append((np.array([t+0.8, t-0.8]), 0.6))
    # C: U com abertura voltada para o robô; fundo entre robô e destino
    C = u_shape(5.0, 5.0, w=4.0, h=3.0, r=0.35)
    # fundo do U: lado do destino (y alto); abertura em y baixo — robô entra e fica preso
    return {'A': (q0, qg, A), 'B': (q0, qg, B), 'C': (q0, qg, C)}

if __name__ == '__main__':
    import sys
    N = 50
    cen = cenarios(); res = {}
    for nome, (q0, qg, obs) in cen.items():
        starts = np.random.default_rng(123).uniform(-0.3, 0.3, size=(N, 2)) + np.array(q0)
        res[nome] = {}
        for met, esc in (('classico', False), ('escape', True)):
            runs = [executa(s, qg, obs, esc, seed=1000+i) for i, s in enumerate(starts)]
            ok = [r for r in runs if r['status'] == 'sucesso']
            from collections import Counter
            print(nome, met, 'sucesso %d/%d' % (len(ok), N), dict(Counter(r['status'] for r in runs)),
                  'comp %.1f' % (np.mean([r['comp'] for r in ok]) if ok else float('nan')),
                  'it %.0f' % (np.mean([r['iters'] for r in ok]) if ok else float('nan')),
                  'trav %.1f' % np.mean([r['travamentos'] for r in runs]))
