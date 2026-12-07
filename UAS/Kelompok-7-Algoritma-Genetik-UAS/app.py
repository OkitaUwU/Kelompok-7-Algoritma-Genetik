"""Aplikasi Streamlit: unggah data, atur parameter, jalankan AG, lihat konvergensi, unduh jadwal.
Jalankan: streamlit run app.py"""
import io, os, shutil, tempfile
import numpy as np, pandas as pd, streamlit as st
from dataclasses import replace
from ga.data import Problem
from ga.engine import Params, run_ga
from ga.export import schedule_df, grid_df

ROOT = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="Penjadwalan Kuliah dengan AG", layout="wide")
st.title("Penjadwalan Kuliah TI UPR dengan Algoritma Genetika")
st.caption("Kelompok 7 - UAS Algoritma Genetik. Data bawaan: 60 sesi, 20 dosen, 10 ruang.")

with st.sidebar:
    st.header("Data")
    up = {n: st.file_uploader(f"{n}.csv (opsional)", type="csv", key=n) for n in ["matkul", "dosen", "ruang", "slot_waktu"]}
    st.header("Parameter AG")
    pop = st.selectbox("Ukuran populasi", [50, 100, 200], 1); gens = st.slider("Generasi", 20, 400, 200, 10)
    pc = st.selectbox("Peluang crossover", [0.6, 0.8, 0.9], 1); pm = st.selectbox("Peluang mutasi", [0.01, 0.05, 0.1], 1)
    sel = st.radio("Seleksi", ["tournament", "roulette"]); cx = st.radio("Crossover", ["uniform", "one_point", "domain"])
    st.header("Peningkatan")
    ad = st.checkbox("Mutasi adaptif", True); rp = st.slider("Peluang repair", 0.0, 1.0, 0.3, 0.1); im = st.slider("Random immigrants", 0.0, 0.2, 0.05, 0.01)
    seed = st.number_input("Seed", 1, 10**6, 1)
    run = st.button("Jalankan AG", type="primary")

def load_problem():
    tmp = tempfile.mkdtemp()
    for n in up:
        dst = os.path.join(tmp, n + ".csv")
        if up[n] is not None: open(dst, "wb").write(up[n].getvalue())
        else: shutil.copy(os.path.join(ROOT, "data", n + ".csv"), dst)
    return Problem(tmp)

if run:
    try: pb = load_problem()
    except Exception as e: st.error(f"Data tidak valid: {e}"); st.stop()
    p = Params(pop=pop, gens=gens, pc=pc, pm=pm, selection=sel, crossover=cx, adaptive=ad, repair=rp, immigrants=im)
    with st.spinner("AG berjalan..."): r = run_ga(pb, p, int(seed))
    c = st.columns(5); c[0].metric("Fitness", f"{r['fit']:.5f}"); c[1].metric("Pelanggaran keras", r["H"]); c[2].metric("Penalti lunak", r["S"])
    c[3].metric("Generasi valid pertama", r["first_valid"] if r["first_valid"] is not None else "-"); c[4].metric("Waktu (detik)", f"{r['time']:.1f}")
    st.subheader("Grafik konvergensi")
    st.line_chart(pd.DataFrame({"Penalti terbaik": r["hist_pen"]}))
    df = schedule_df(pb, r["slot"], r["room"]); gr = grid_df(pb, r["slot"], r["room"])
    st.subheader("Jadwal (hari x periode)"); st.dataframe(gr, use_container_width=True)
    st.subheader("Daftar sesi"); st.dataframe(df, use_container_width=True)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf) as w: df.to_excel(w, sheet_name="Daftar Sesi", index=False); gr.to_excel(w, sheet_name="Hari x Periode")
    st.download_button("Unduh Excel", buf.getvalue(), "jadwal.xlsx"); st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8-sig"), "jadwal.csv")
else:
    st.info("Atur parameter di sisi kiri lalu klik **Jalankan AG**.")
