# Kelompok 7 - Optimasi Penjadwalan Kuliah dengan Algoritma Genetika (Tahap UAS)

Proyek mata kuliah Algoritma Genetik, Jurusan Teknik Informatika, Fakultas Teknik, Universitas Palangka Raya.
Dosen pengampu: Novera Kristianti, S.T., M.T.

Tahap UAS mengembangkan AG dasar dari UTS menjadi AG yang menangani kendala lunak pada data skala lebih besar
(**60 sesi mata kuliah, 20 dosen, 10 ruang, 60 slot waktu = 5 hari x 12 periode**), diuji lewat eksperimen terkontrol,
dibandingkan dengan Hill Climbing, Simulated Annealing, dan Greedy, serta dikemas dalam aplikasi Streamlit.
Seluruh operator AG ditulis sendiri (tanpa DEAP/PyGAD); NumPy hanya dipakai untuk vektorisasi.

## Struktur
| Berkas / folder | Isi |
|---|---|
| `data/` | `matkul.csv`, `dosen.csv`, `ruang.csv`, `slot_waktu.csv` (dibangun oleh `build_data.py`) |
| `ga/data.py` | Pemuatan data dan struktur masalah, bobot kendala |
| `ga/fitness.py` | Kendala keras H1-H5, kendala lunak S1-S6, fitness = 1/(1+penalti) |
| `ga/operators.py` | Seleksi (turnamen, roulette), crossover (satu titik, uniform, domain), mutasi, repair |
| `ga/engine.py` | Loop evolusi, elitisme, mutasi adaptif, random immigrants |
| `ga/baselines.py` | Hill Climbing, Simulated Annealing, Greedy |
| `ga/export.py` | Tabel jadwal, ekspor CSV/Excel |
| `run_uas.py` | Eksperimen: tuning (54 konfigurasi), ablasi (6 varian x 30 run), perbandingan (5 metode x 30 run) |
| `analyze.py` | Tabel ringkasan, uji statistik, grafik, jadwal terbaik |
| `app.py` | Aplikasi Streamlit |
| `tests/test_uas.py` | Unit test (11 test) |
| `hasil/` | Keluaran eksperimen (CSV, Excel, PNG, JSON) |
| `laporan/` | Laporan UAS (Word) |

## Cara menjalankan
```bash
pip install -r requirements.txt
python build_data.py                 # opsional: membangun ulang data/
python -m unittest tests.test_uas    # unit test
python run_uas.py all                # seluruh eksperimen (sekitar 25-30 menit pada 1 core)
python run_uas.py all --quick        # uji cepat beberapa menit
python analyze.py                    # tabel, uji statistik, grafik, jadwal terbaik
streamlit run app.py                 # aplikasi
```
Semua run memakai seed tetap (tuning 1001-1005; ablasi dan perbandingan 1-30) sehingga hasil dapat direproduksi.

## Catatan data
- Jadwal sumber: Jadwal Kuliah Prodi TI FT UPR Semester Ganjil 2026/2027 (42 sesi) dan Genap 2025/2026 (18 sesi).
- Nama ruang (GKTA-LT4, GKTA-LT5, FT4-FT9, AUDIT, AULA FT) dan 12 periode 50 menit (07.00-17.00) diambil dari jadwal TI;
  periode Jumat 12.00-12.50 tidak dipakai. Satu SKS = satu periode berurutan.
- Kapasitas ruang dan slot yang dihindari dosen **disimulasikan** (tidak tercantum di jadwal).
- Sesi kelas gabungan (Kalkulus I, Bahasa Inggris) mengikat dua kelompok mahasiswa sekaligus.
