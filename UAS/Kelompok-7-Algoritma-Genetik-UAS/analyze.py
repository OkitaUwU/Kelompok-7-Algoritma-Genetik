"""Pengolahan hasil: tabel ringkasan, uji statistik, grafik, dan ekspor jadwal terbaik. Jalankan setelah run_uas.py."""
import os, json, pickle
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy import stats
from ga.data import Problem, W_HARD, W_SOFT
from ga.baselines import greedy
from ga.export import export, grid_df
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, "hasil"); pb = Problem(os.path.join(ROOT, "data"))
plt.rcParams.update({"font.family": "serif", "font.size": 10, "figure.dpi": 150})
R = {}
# --- tuning
t = pd.read_csv(f"{OUT}/tuning.csv"); t["valid"] = t.H == 0
g = t.groupby(["pop", "pc", "pm", "seleksi"]).agg(pen_rata=("pen", "mean"), pen_med=("pen", "median"), valid=("valid", "sum"), S_rata=("S", "mean"), waktu=("time", "mean")).reset_index().sort_values("pen_rata")
g.to_csv(f"{OUT}/tuning_ringkasan.csv", index=False)
R["tuning_top"] = g.head(8).round(2).to_dict("records"); R["tuning_bottom"] = g.tail(3).round(2).to_dict("records")
R["tuning_marginal"] = {f: t.groupby(f).pen.mean().round(1).to_dict() for f in ["pop", "pc", "pm", "seleksi"]}
R["tuning_marginal_med"] = {f: t.groupby(f).pen.median().round(1).to_dict() for f in ["pop", "pc", "pm", "seleksi"]}
R["tuning_valid_runs"] = int(t.valid.sum()); R["tuning_runs"] = len(t); R["tuning_configs"] = len(g)
fig, ax = plt.subplots(1, 4, figsize=(11, 2.8))
for a, f, ttl in zip(ax, ["pop", "pc", "pm", "seleksi"], ["Ukuran populasi", "Peluang crossover", "Peluang mutasi", "Seleksi"]):
    m = t.groupby(f).pen.mean(); a.bar([str(x) for x in m.index], m.values, color="#4C72B0"); a.set_yscale("log"); a.set_title(ttl, fontsize=10)
ax[0].set_ylabel("Rata-rata penalti akhir"); plt.tight_layout(); plt.savefig(f"{OUT}/tuning_marginal.png"); plt.close()
# --- ablasi
a = pd.read_csv(f"{OUT}/ablasi.csv"); hist_a, best_a, base = pickle.load(open(f"{OUT}/ablasi.pkl", "rb"))
def summ(d):
    return dict(n=len(d), valid=int((d.H == 0).sum()), pen_mean=d.pen.mean(), pen_sd=d.pen.std(ddof=1), pen_min=d.pen.min(), pen_max=d.pen.max(),
                S_mean=d.S.mean(), fit_mean=d.fit.mean(), fv_mean=d.first_valid.mean() if d.first_valid.notna().any() else np.nan, fv_sd=d.first_valid.std(ddof=1) if d.first_valid.notna().sum() > 1 else np.nan,
                time_mean=d.time.mean(), time_sd=d.time.std(ddof=1), **{k: d[k].mean() for k in ["S1", "S2", "S3", "S4", "S5", "S6"]})
R["ablasi"] = {m: summ(d) for m, d in a.groupby("metode", sort=False)}
R["base"] = dict(pop=base.pop, pc=base.pc, pm=base.pm, seleksi=base.selection, gens=base.gens)
fig, ax = plt.subplots(figsize=(6, 3)); names = list(R["ablasi"]); ax.bar(names, [R["ablasi"][n]["pen_mean"] for n in names], yerr=[R["ablasi"][n]["pen_sd"] for n in names], color="#55A868", capsize=3)
ax.set_yscale("log"); ax.set_ylabel("Penalti akhir (rata-rata ± SD)"); plt.xticks(rotation=20); plt.tight_layout(); plt.savefig(f"{OUT}/ablasi.png"); plt.close()
# --- perbandingan
c = pd.read_csv(f"{OUT}/perbandingan.csv"); h2, b2, base, top, E = pickle.load(open(f"{OUT}/perbandingan.pkl", "rb"))
R["top"] = top; R["E"] = int(E)
order = [m for m in c.metode.unique()]
R["banding"] = {m: summ(d) for m, d in c.groupby("metode", sort=False)}
ref = [m for m in order if m.startswith("AG-terbaik")][0]; x = c[c.metode == ref].pen.values; R["uji"] = {}
for m in order:
    if m == ref: continue
    y = c[c.metode == m].pen.values
    u = stats.mannwhitneyu(x, y, alternative="two-sided"); tt = stats.ttest_ind(x, y, equal_var=False)
    R["uji"][m] = dict(U=float(u.statistic), p_mw=float(u.pvalue), t=float(tt.statistic), p_t=float(tt.pvalue), mean_diff=float(x.mean() - y.mean()))
# batas atas penalti lunak jadwal valid (dasar pemilihan bobot keras)
gs = [greedy(pb, 5000 + s) for s in range(300)]; R["soft_greedy_max"] = int(max(r["S"] for r in gs if r["H"] == 0)); R["soft_greedy_mean"] = float(np.mean([r["S"] for r in gs]))
R["soft_max_all"] = int(c[c.H == 0].S.max())
fig, ax = plt.subplots(figsize=(7, 3.2)); data = [c[c.metode == m].S[c.H == 0].values for m in order]
ax.boxplot(data, tick_labels=[m.replace(" (", "\n(") for m in order], showmeans=True); ax.set_ylabel("Penalti lunak jadwal valid"); plt.xticks(fontsize=8); plt.tight_layout(); plt.savefig(f"{OUT}/boxplot_perbandingan.png"); plt.close()
# konvergensi
def mean_curve(prefix, step):
    cs = [v for (k, s), v in h2.items() if k.startswith(prefix)]; L = min(len(v) for v in cs); M = np.mean([v[:L] for v in cs], 0); return np.arange(L) * step, M
fig, ax = plt.subplots(figsize=(7, 3.4))
for pre, step, lab, col in [("AG-terbaik", base.pop, "AG terbaik", "#C44E52"), ("AG-UTS", 100, "AG-UTS", "#8172B2"), ("Hill", 20, "Hill Climbing", "#55A868"), ("Simulated", 20, "Simulated Annealing", "#4C72B0")]:
    xx, yy = mean_curve(pre, step); ax.plot(xx, yy, label=lab, color=col)
ax.set_yscale("log"); ax.set_xlabel("Jumlah evaluasi fitness"); ax.set_ylabel("Penalti terbaik (rata-rata 30 run)"); ax.legend(); ax.grid(alpha=.3); plt.tight_layout(); plt.savefig(f"{OUT}/konvergensi.png"); plt.close()
# konvergensi AG tiap varian (ablasi)
fig, ax = plt.subplots(figsize=(7, 3.4))
for nm in R["ablasi"]:
    cs = [v for (k, s), v in hist_a.items() if k == nm]; ax.plot(np.mean(cs, 0), label=nm)
ax.set_yscale("log"); ax.set_xlabel("Generasi"); ax.set_ylabel("Penalti terbaik (rata-rata 30 run)"); ax.legend(fontsize=8); ax.grid(alpha=.3); plt.tight_layout(); plt.savefig(f"{OUT}/konvergensi_ablasi.png"); plt.close()
# --- jadwal terbaik
bs = b2["AG-terbaik"]; df, gr = export(pb, bs["slot"], bs["room"], OUT)
R["jadwal_terbaik"] = {k: int(bs[k]) for k in ["H", "S", "S1", "S2", "S3", "S4", "S5", "S6"]}; R["jadwal_terbaik"]["fit"] = bs["fit"]
gr.to_csv(f"{OUT}/jadwal_hari_periode.csv", encoding="utf-8-sig")
df.to_dict("records"); df.to_json(f"{OUT}/jadwal_terbaik.json", orient="records", force_ascii=False)
# --- diagram alir
fig, ax = plt.subplots(figsize=(5.2, 7.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 22)
steps = ["Mulai: muat data (60 sesi, 20 dosen, 10 ruang)", "Inisialisasi populasi acak (slot, ruang)", "Hitung penalti dan fitness 1/(1+penalti)", "Elitisme: salin 2 individu terbaik",
         "Seleksi induk (turnamen / roulette)", "Crossover (satu titik / uniform / domain) dengan peluang pc", "Mutasi (pm; adaptif saat stagnan)", "Repair gen bentrok + random immigrants",
         "Evaluasi populasi baru", "Generasi maksimum tercapai?", "Keluaran: jadwal terbaik, CSV/Excel, grafik"]
ys = np.linspace(20.8, 1.2, len(steps))
for i, (s, y) in enumerate(zip(steps, ys)):
    ax.add_patch(FancyBboxPatch((0.6, y - .7), 8.8, 1.4, boxstyle="round,pad=0.05", fc="#DDEAF6" if i != 9 else "#FBE5C8", ec="k"))
    ax.text(5, y, s, ha="center", va="center", fontsize=8.5)
    if i < len(steps) - 1: ax.annotate("", (5, ys[i + 1] + .75), (5, y - .75), arrowprops=dict(arrowstyle="->"))
ax.annotate("", (9.4, ys[4]), (9.4, ys[9]), arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0"))
ax.plot([9.4, 9.4], [ys[9], ys[4]], "k-", lw=.8); ax.plot([9.4, 9.4], [ys[9], ys[9]], "k-"); ax.text(9.55, (ys[4] + ys[9]) / 2, "tidak", rotation=90, va="center", fontsize=8)
plt.savefig(f"{OUT}/diagram_alir.png", bbox_inches="tight"); plt.close()
R["W_HARD"] = W_HARD; R["W_SOFT"] = W_SOFT
json.dump(R, open(f"{OUT}/ringkasan.json", "w"), indent=1, default=float, ensure_ascii=False)
print(json.dumps({k: R[k] for k in ["top", "E", "base", "soft_greedy_max", "soft_max_all", "jadwal_terbaik"]}, default=float, indent=1))
for m, v in R["banding"].items(): print(m, {k: round(float(v[k]), 2) for k in ["valid", "pen_mean", "pen_sd", "pen_min", "time_mean"]})
for m, v in R["uji"].items(): print(m, round(v["p_mw"], 5), round(v["p_t"], 5))
