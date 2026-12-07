"""Metode pembanding: Hill Climbing, Simulated Annealing, dan Greedy (konstruktif acak)."""
import time, math
import numpy as np
from .data import NSLOT, NP, MAX_LEC, MAX_GRP
from .fitness import evaluate
from . import operators as op

def _neighbours(pb, s, r, B, rng):
    S = np.tile(s, (B, 1)); R = np.tile(r, (B, 1))
    g = rng.integers(0, pb.n, B); a = np.arange(B); kind = rng.integers(0, 3, B)
    S[a, g] = np.where(kind != 1, rng.integers(0, NSLOT, B), S[a, g])
    R[a, g] = np.where(kind != 0, rng.integers(0, pb.nr, B), R[a, g])
    return S, R

def _final(pb, s, r, hist, evals, t0):
    f = evaluate(pb, s[None], r[None])
    fv = next((i for i, v in enumerate(hist) if v < 1000), None)
    return dict(slot=s, room=r, fit=float(f["fit"][0]), hist_pen=np.array(hist), hist_best=1 / (1 + np.array(hist)),
                first_valid=fv, evals=evals, time=time.perf_counter() - t0, **{k: int(v[0]) for k, v in f.items() if k != "fit"})

def hill_climbing(pb, evals, seed, B=20):
    """HC steepest-ascent atas B tetangga acak; bergerak jika penalti tidak memburuk."""
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    s, r = op.init_pop(pb, 1, rng); s, r = s[0], r[0]; cur = evaluate(pb, s[None], r[None])["pen"][0]; hist = [cur]
    for _ in range(evals // B):
        S, R = _neighbours(pb, s, r, B, rng); pen = evaluate(pb, S, R)["pen"]; j = int(np.argmin(pen))
        if pen[j] <= cur: s, r, cur = S[j], R[j], pen[j]
        hist.append(cur)
    return _final(pb, s, r, hist, evals, t0)

def simulated_annealing(pb, evals, seed, B=20, T0=300.0, T1=0.5):
    """SA dengan kandidat terbaik dari B tetangga per langkah, pendinginan geometrik."""
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    s, r = op.init_pop(pb, 1, rng); s, r = s[0], r[0]; cur = evaluate(pb, s[None], r[None])["pen"][0]
    best = (cur, s.copy(), r.copy()); hist = [cur]; steps = evals // B; T = T0; a = (T1 / T0) ** (1 / max(steps - 1, 1))
    for _ in range(steps):
        S, R = _neighbours(pb, s, r, B, rng); pen = evaluate(pb, S, R)["pen"]; j = int(np.argmin(pen)); d = pen[j] - cur
        if d <= 0 or rng.random() < math.exp(-d / T): s, r, cur = S[j], R[j], pen[j]
        if cur < best[0]: best = (cur, s.copy(), r.copy())
        hist.append(best[0]); T *= a
    return _final(pb, best[1], best[2], hist, evals, t0)

def greedy(pb, seed):
    """Greedy konstruktif: sesi diurutkan menurut beban (SKS x peserta, dengan derau acak); tiap sesi ditempatkan
    pada slot sah dengan biaya lokal terkecil dan ruang paling kecil yang masih muat dan kosong."""
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    order = sorted(range(pb.n), key=lambda i: -(pb.L[i] * pb.stu[i]) * rng.uniform(0.7, 1.3))
    slot = np.zeros(pb.n, int); room = np.zeros(pb.n, int)
    occ_l, occ_r, occ_g = set(), set(), set(); gd = {}; ld = {}
    ordr = np.argsort(pb.cap, kind="stable")
    for i in order:
        L = int(pb.L[i]); best = None; bc = 1e18
        for s in pb.valid_starts[L]:
            ts = range(s, s + L)
            if any((pb.lec[i], t) in occ_l for t in ts) or any((g, t) in occ_g for g in pb.grp_of[i] for t in ts): continue
            rr = next((int(x) for x in ordr if pb.cap[x] >= pb.stu[i] and all((int(x), t) not in occ_r for t in ts)), None)
            if rr is None: continue
            d = s // NP; p = s % NP
            c = 3 * (pb.cum[pb.lec[i], s + L] - pb.cum[pb.lec[i], s])
            for g in pb.grp_of[i]:
                lst = gd.get((g, d), [])
                if lst:
                    gap = min(abs(p - e) if p >= e else abs(st - (p + L)) for st, e in lst) if all(not (st < p + L and p < e) for st, e in lst) else 99
                    c += 2 * gap
                c += max(sum(e - st for st, e in lst) + L - MAX_GRP, 0)
            c += 2 * max(ld.get((pb.lec[i], d), 0) + L - MAX_LEC, 0) + rng.random() * 0.5
            if c < bc: bc, best = c, (s, rr)
        if best is None:
            best = (pb.valid_starts[L][rng.integers(len(pb.valid_starts[L]))], pb.rooms_ok[i][0])
        s, rr = best; slot[i], room[i] = s, rr; d, p = divmod(s, NP)
        for t in range(s, s + L):
            occ_l.add((pb.lec[i], t)); occ_r.add((rr, t))
            for g in pb.grp_of[i]: occ_g.add((g, t))
        for g in pb.grp_of[i]: gd.setdefault((g, d), []).append((p, p + L))
        ld[(pb.lec[i], d)] = ld.get((pb.lec[i], d), 0) + L
    f = evaluate(pb, slot[None], room[None]); pen = float(f["pen"][0])
    return dict(slot=slot, room=room, fit=float(f["fit"][0]), hist_pen=np.array([pen]), hist_best=np.array([1 / (1 + pen)]),
                first_valid=0 if f["H"][0] == 0 else None, evals=1, time=time.perf_counter() - t0, **{k: int(v[0]) for k, v in f.items() if k != "fit"})
