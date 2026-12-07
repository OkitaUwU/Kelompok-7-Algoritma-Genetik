"""Eksperimen UAS: tuning parameter, ablasi peningkatan operator, dan perbandingan metode.
Pemakaian: python run_uas.py [tune|ablate|compare|all] [--quick]   (hasil di hasil/)"""
import sys, os, csv, itertools, pickle, time
import numpy as np
from dataclasses import replace
from ga.data import Problem
from ga.engine import Params, run_ga
from ga.baselines import hill_climbing, simulated_annealing, greedy
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, "hasil")
QUICK = "--quick" in sys.argv
NRUN = 3 if QUICK else 30; NTUNE = 2 if QUICK else 5; GENS = 30 if QUICK else 200; TGENS = 30 if QUICK else 150
METRICS = ["fit", "pen", "H", "S", "S1", "S2", "S3", "S4", "S5", "S6", "first_valid", "evals", "time"]

def row(name, seed, r): return dict(metode=name, seed=seed, **{k: r[k] for k in METRICS})
def save(rows, fn):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def load(fn):
    with open(os.path.join(OUT, fn), encoding="utf-8") as f: return list(csv.DictReader(f))

def tune(pb):
    rows = []
    for pop, pc, pm, sel in itertools.product([50, 100, 200], [0.6, 0.8, 0.9], [0.01, 0.05, 0.1], ["tournament", "roulette"]):
        p = Params(pop=pop, gens=TGENS, pc=pc, pm=pm, selection=sel)
        for s in range(1, NTUNE + 1):
            r = run_ga(pb, p, 1000 + s)
            rows.append(dict(pop=pop, pc=pc, pm=pm, seleksi=sel, seed=s, **{k: r[k] for k in ["fit", "pen", "H", "S", "first_valid", "evals", "time"]}))
        print("tune", pop, pc, pm, sel, flush=True)
    save(rows, "tuning.csv")

def best_params():
    rows = load("tuning.csv"); g = {}
    for r in rows: g.setdefault((r["pop"], r["pc"], r["pm"], r["seleksi"]), []).append(float(r["pen"]))
    k = min(g, key=lambda x: np.mean(g[x]))
    return Params(pop=int(k[0]), pc=float(k[1]), pm=float(k[2]), selection=k[3], gens=GENS)

VARIAN = {"AG-dasar": {}, "AG+A": dict(adaptive=True), "AG+R": dict(repair=0.3), "AG+I": dict(immigrants=0.05),
          "AG+D": dict(crossover="domain"), "AG+ARID": dict(adaptive=True, repair=0.3, immigrants=0.05, crossover="domain")}

def ablate(pb):
    base = best_params(); rows = []; hist = {}; best = {}
    for nm, kw in VARIAN.items():
        for s in range(1, NRUN + 1):
            r = run_ga(pb, replace(base, **kw), s); rows.append(row(nm, s, r)); hist[(nm, s)] = r["hist_pen"]
            if nm not in best or r["pen"] < best[nm]["pen"]: best[nm] = r
        print("ablate", nm, np.mean([x["pen"] for x in rows if x["metode"] == nm]), flush=True)
    save(rows, "ablasi.csv"); pickle.dump((hist, best, base), open(os.path.join(OUT, "ablasi.pkl"), "wb"))

def compare(pb):
    hist, best, base = pickle.load(open(os.path.join(OUT, "ablasi.pkl"), "rb"))
    rows = [x for x in load("ablasi.csv")]
    mean = {nm: np.mean([float(x["pen"]) for x in rows if x["metode"] == nm]) for nm in VARIAN}
    top = min(mean, key=mean.get); E = base.pop * (base.gens + 1)
    out = [dict(x, metode="AG-terbaik (%s)" % top) for x in rows if x["metode"] == top]
    h2 = {("AG-terbaik", s): hist[(top, s)] for s in range(1, NRUN + 1)}; b2 = {"AG-terbaik": best[top]}
    uts = Params(pop=100, gens=E // 100 - 1, pc=0.8, pm=0.05)
    for nm, fn in [("AG-UTS", lambda s: run_ga(pb, uts, s)), ("Hill Climbing", lambda s: hill_climbing(pb, E, s)),
                   ("Simulated Annealing", lambda s: simulated_annealing(pb, E, s)), ("Greedy", lambda s: greedy(pb, s))]:
        for s in range(1, NRUN + 1):
            r = fn(s); out.append(row(nm, s, r)); h2[(nm, s)] = r["hist_pen"]
            if nm not in b2 or r["pen"] < b2[nm]["pen"]: b2[nm] = r
        print("compare", nm, flush=True)
    save(out, "perbandingan.csv"); pickle.dump((h2, b2, base, top, E), open(os.path.join(OUT, "perbandingan.pkl"), "wb"))

if __name__ == "__main__":
    pb = Problem(os.path.join(ROOT, "data")); st = [a for a in sys.argv[1:] if not a.startswith("--")] or ["all"]
    t0 = time.time()
    for name, fn in (("tune", tune), ("ablate", ablate), ("compare", compare)):
        if name in st or "all" in st: fn(pb)
    print("selesai %.0f detik" % (time.time() - t0))
