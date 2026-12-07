import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ga.data import Problem, NP
from ga.fitness import evaluate
from ga import operators as op
from ga.engine import Params, run_ga
from ga.baselines import greedy, hill_climbing
PB = Problem(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"))

def valid_schedule():
    return greedy(PB, 1)

class T(unittest.TestCase):
    def test_skala_data(self):
        self.assertEqual((PB.n, len(PB.lec_names), PB.nr), (60, 20, 10))
        self.assertEqual(PB.rooms[0]["ruang"], "GKTA-LT4")
    def test_jadwal_valid_fitness_dan_H(self):
        r = valid_schedule(); self.assertEqual(r["H"], 0); self.assertAlmostEqual(r["fit"], 1 / (1 + r["pen"]))
    def test_bentrok_dosen(self):
        r = valid_schedule(); s, rm = r["slot"].copy(), r["room"].copy()
        i, j = int(PB.LI[0]), int(PB.LJ[0]); s[j] = s[i]; e = evaluate(PB, s[None], rm[None]); self.assertGreaterEqual(e["H1"][0], 1)
    def test_bentrok_ruang(self):
        r = valid_schedule(); s, rm = r["slot"].copy(), r["room"].copy()
        s[1], rm[1] = s[0], rm[0]; e = evaluate(PB, s[None], rm[None]); self.assertGreaterEqual(e["H2"][0], 1)
    def test_bentrok_kelompok(self):
        r = valid_schedule(); s = r["slot"].copy(); i, j = int(PB.GI[0]), int(PB.GJ[0]); s[j] = s[i]
        e = evaluate(PB, s[None], r["room"][None]); self.assertGreaterEqual(e["H3"][0], 1)
    def test_kapasitas(self):
        r = valid_schedule(); rm = r["room"].copy(); i = int(np.argmax(PB.stu)); rm[i] = int(np.argmin(PB.cap))
        self.assertGreaterEqual(evaluate(PB, r["slot"][None], rm[None])["H4"][0], 1)
    def test_blok_tidak_sah(self):
        r = valid_schedule(); s = r["slot"].copy(); i = int(np.argmax(PB.L)); s[i] = 11   # SKS 3 mulai periode 12
        self.assertGreaterEqual(evaluate(PB, s[None], r["room"][None])["H5"][0], 1)
        s[i] = 4 * NP + 5  # Jumat 11.10 selama 3 periode melewati 12.00
        self.assertGreaterEqual(evaluate(PB, s[None], r["room"][None])["H5"][0], 1)
    def test_operator(self):
        rng = np.random.default_rng(0); S, R = op.init_pop(PB, 10, rng)
        for kind in ("one_point", "uniform", "domain"):
            (a, _), (b, _) = op.crossover(PB, kind, S[:5], R[:5], S[5:], R[5:], rng)
            self.assertTrue(np.all((a == S[:5]) | (a == S[5:]))); self.assertEqual(a.shape, (5, 60))
        s2, r2 = op.mutate(PB, S, R, 0.0, rng); self.assertTrue((s2 == S).all() and (r2 == R).all())
        fit = np.array([0.1] * 9 + [1.0]); self.assertEqual(op.select_tournament(fit, rng, 5, 3).shape, (5,))
    def test_repair_menghilangkan_bentrok(self):
        rng = np.random.default_rng(1); S, R = op.init_pop(PB, 1, rng); s, r = op.repair(PB, S[0], R[0], rng)
        before = evaluate(PB, S, R)["H"][0]; after = evaluate(PB, s[None], r[None])["H"][0]
        self.assertLess(after, before); self.assertEqual(after, 0)
    def test_reproduksibel_dan_elitisme(self):
        p = Params(pop=30, gens=15); a = run_ga(PB, p, 5); b = run_ga(PB, p, 5)
        self.assertEqual(a["fit"], b["fit"]); self.assertTrue(np.all(np.diff(a["hist_best"]) >= -1e-15))
    def test_greedy_valid_dan_hc(self):
        self.assertEqual(greedy(PB, 3)["H"], 0); self.assertEqual(hill_climbing(PB, 4000, 1)["evals"], 4000)
if __name__ == "__main__":
    unittest.main()
