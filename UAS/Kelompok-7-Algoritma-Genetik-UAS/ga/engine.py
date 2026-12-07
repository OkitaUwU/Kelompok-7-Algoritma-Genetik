"""Mesin AG: loop evolusi dengan elitisme, mutasi adaptif, repair, dan random immigrants (opsional)."""
import time
from dataclasses import dataclass
import numpy as np
from .fitness import evaluate
from . import operators as op

@dataclass
class Params:
    pop: int = 100
    gens: int = 150
    pc: float = 0.8
    pm: float = 0.05
    elit: int = 2
    selection: str = "tournament"   # tournament | roulette
    crossover: str = "uniform"      # one_point | uniform | domain
    k: int = 3
    adaptive: bool = False
    repair: float = 0.0             # peluang repair per anak
    immigrants: float = 0.0         # fraksi populasi diganti individu acak tiap generasi
    def tag(self):
        e = "".join(c for c, on in (("A", self.adaptive), ("R", self.repair > 0), ("I", self.immigrants > 0), ("D", self.crossover == "domain")) if on)
        return "AG-dasar" if not e else "AG+" + e

def run_ga(pb, p, seed):
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    S, R = op.init_pop(pb, p.pop, rng)
    ev = evaluate(pb, S, R); evals = p.pop
    hist_best, hist_mean, hist_pen = [], [], []; first_valid = None
    best_pen = np.inf; stag = 0; best = None
    for g in range(p.gens + 1):
        fit = ev["fit"]; bi = int(np.argmax(fit))
        if ev["pen"][bi] < best_pen - 1e-12: best_pen = ev["pen"][bi]; stag = 0
        else: stag += 1
        if best is None or fit[bi] >= best[0]: best = (fit[bi], S[bi].copy(), R[bi].copy())
        if first_valid is None and ev["H"][bi] == 0: first_valid = g
        hist_best.append(fit[bi]); hist_mean.append(fit.mean()); hist_pen.append(ev["pen"][bi])
        if g == p.gens: break
        order = np.argsort(-fit); m = p.pop - p.elit; npair = (m + 1) // 2
        sel = (lambda n: op.select_tournament(fit, rng, n, p.k)) if p.selection == "tournament" else (lambda n: op.select_roulette(fit, rng, n))
        i1, i2 = sel(npair), sel(npair)
        (c1s, c1r), (c2s, c2r) = op.crossover(pb, p.crossover, S[i1], R[i1], S[i2], R[i2], rng)
        do = (rng.random(npair) < p.pc)[:, None]
        c1s, c1r = np.where(do, c1s, S[i1]), np.where(do, c1r, R[i1])
        c2s, c2r = np.where(do, c2s, S[i2]), np.where(do, c2r, R[i2])
        cs = np.concatenate([c1s, c2s])[:m]; cr = np.concatenate([c1r, c2r])[:m]
        pm = min(0.3, p.pm * (1 + min(stag, 25) / 5.0)) if p.adaptive else p.pm
        cs, cr = op.mutate(pb, cs, cr, pm, rng)
        if p.repair > 0:
            for j in np.nonzero(rng.random(m) < p.repair)[0]:
                cs[j], cr[j] = op.repair(pb, cs[j], cr[j], rng)
        if p.immigrants > 0:
            ni = max(1, int(round(p.immigrants * p.pop)))
            a, b = op.init_pop(pb, ni, rng); cs[-ni:], cr[-ni:] = a, b
        S = np.concatenate([S[order[:p.elit]], cs]); R = np.concatenate([R[order[:p.elit]], cr])
        ev = evaluate(pb, S, R); evals += p.pop
    fin = evaluate(pb, best[1][None], best[2][None])
    return dict(slot=best[1], room=best[2], fit=float(best[0]), hist_best=np.array(hist_best), hist_mean=np.array(hist_mean),
                hist_pen=np.array(hist_pen), first_valid=first_valid, evals=evals, time=time.perf_counter() - t0,
                **{k: int(v[0]) for k, v in fin.items() if k != "fit"})
