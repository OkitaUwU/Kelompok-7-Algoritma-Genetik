"""Membangun laporan UAS (Word, Times New Roman 12, format artikel) dari hasil/ringkasan.json dan data/."""
import json, csv, os, math
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f"{ROOT}/hasil"
R = json.load(open(f"{OUT}/ringkasan.json", encoding="utf-8"))
rd = lambda fn: list(csv.DictReader(open(f"{ROOT}/data/{fn}", encoding="utf-8", newline="")))
mk, rg, sl, ds = rd("matkul.csv"), rd("ruang.csv"), rd("slot_waktu.csv"), rd("dosen.csv")
jd = json.load(open(f"{OUT}/jadwal_terbaik.json", encoding="utf-8"))
doc = Document(); FONT = "Times New Roman"
def setfont(style, size=12, bold=None):
    style.font.name = FONT; style.font.size = Pt(size); style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if bold is not None: style.font.bold = bold
    style.font.color.rgb = None
sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2.5), Cm(2.5), Cm(2.5)
st = doc.styles; setfont(st["Normal"]); st["Normal"].paragraph_format.space_after = Pt(0)
for h, sz in (("Heading 1", 12), ("Heading 2", 12)):
    setfont(st[h], 12, True); st[h].font.italic = (h == "Heading 2"); st[h].paragraph_format.space_before = Pt(12); st[h].paragraph_format.space_after = Pt(6); st[h].paragraph_format.keep_with_next = True
LS = 1.5
def fmt(p, al=WD_ALIGN_PARAGRAPH.JUSTIFY, ls=LS, indent=True, after=6, keep=False):
    p.alignment = al; p.paragraph_format.line_spacing = ls; p.paragraph_format.space_after = Pt(after)
    if indent: p.paragraph_format.first_line_indent = Cm(1)
    if keep: p.paragraph_format.keep_with_next = True
    return p
def run(p, t, b=False, i=False, size=None, font=None):
    r = p.add_run(t); r.bold = b; r.italic = i; r.font.name = font or FONT; r._element.rPr.rFonts.set(qn("w:eastAsia"), font or FONT)
    if size: r.font.size = Pt(size)
    return r
def P(t, **k):
    p = doc.add_paragraph(); parts = t.split("**")
    for n, s in enumerate(parts): run(p, s, b=(n % 2 == 1))
    return fmt(p, **k)
def H1(t): return doc.add_paragraph(t, style="Heading 1")
def H2(t): return doc.add_paragraph(t, style="Heading 2")
def LST(items, num=True):
    for n, t in enumerate(items, 1):
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1.25); p.paragraph_format.first_line_indent = Cm(-0.75)
        parts = (f"{n}. " if num else "- " + "") + t; q = parts.split("**")
        for k, s in enumerate(q): run(p, s, b=(k % 2 == 1))
        fmt(p, indent=False, after=3)
def CAP(t, above=True):
    p = doc.add_paragraph(); run(p, t, b=False); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.0, indent=False, after=4 if above else 10, keep=above); return p
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), color); tcPr.append(sh)
def TBL(rows, widths, size=10, align=None, caption=None):
    if caption: CAP(caption)
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j); c.width = Cm(widths[j]); p = c.paragraphs[0]; p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or (align and align[j] == "c")) else WD_ALIGN_PARAGRAPH.LEFT
            run(p, str(v), b=(i == 0), size=size)
            if i == 0: shade(c, "D9D9D9")
    if rows: 
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    doc.add_paragraph().paragraph_format.space_after = Pt(6); return t
def CODE(lines):
    for l in lines:
        p = doc.add_paragraph(); run(p, l if l else " ", size=9, font="Courier New"); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
def FIG(fn, w, cap):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.add_run().add_picture(f"{OUT}/{fn}", width=Cm(w)); CAP(cap, above=False)
def f1(x): return f"{x:.1f}".replace(".", ",")
def f2(x): return f"{x:.2f}".replace(".", ",")
def n0(x): return f"{int(round(x)):,}".replace(",", ".")
# nomor halaman
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; r_ = fp.add_run(); r_.font.name = FONT; r_.font.size = Pt(12)
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
    else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    r_._r.append(e)

A, B, U, ban, ab, uji = R["base"], R["banding"], R["uji"], R["banding"], R["ablasi"], R["uji"]
ref = [k for k in B if k.startswith("AG-terbaik")][0]; ag, uts, hc, sa, gr = B[ref], B["AG-UTS"], B["Hill Climbing"], B["Simulated Annealing"], B["Greedy"]
def pv(p): return "< 0,001" if p < 0.001 else f3(p)
def f3(x): return f"{x:.3f}".replace(".", ",")
# ================= JUDUL & ABSTRAK =================
p = doc.add_paragraph(); run(p, "PENGEMBANGAN DAN EVALUASI EKSPERIMENTAL ALGORITMA GENETIKA UNTUK OPTIMASI PENJADWALAN KULIAH SKALA BESAR PADA PROGRAM STUDI TEKNIK INFORMATIKA UNIVERSITAS PALANGKA RAYA", b=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 10)
p = doc.add_paragraph(); run(p, "Bintang Saputra Kahaya (2430205030033), Jeremy Michael (2430105030010), Khairullah (2430305030012), Regio Gatang Akar (2430205030006), Rio Devasya (2430205030020)", b=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 4)
p = doc.add_paragraph(); run(p, "Kelompok 7, Jurusan Teknik Informatika, Fakultas Teknik, Universitas Palangka Raya, 2026", i=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 2)
p = doc.add_paragraph(); run(p, "Laporan Ujian Akhir Semester mata kuliah Algoritma Genetik. Dosen pengampu: Novera Kristianti, S.T., M.T.", i=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 12)
p = doc.add_paragraph(); run(p, "Abstrak", b=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 4)
P(f"Penjadwalan kuliah (University Course Timetabling Problem) adalah masalah optimasi kombinatorial yang sulit diselesaikan secara manual. Penelitian ini mengembangkan algoritma genetika (AG) dari tahap UTS yang hanya mengatasi kendala keras pada 20 sesi menjadi AG yang menangani kendala lunak pada data skala lebih besar, yaitu 60 sesi mata kuliah Teknik Informatika UPR, 20 dosen, 10 ruang, dan 60 slot waktu (5 hari × 12 periode 50 menit). Fitness dirumuskan sebagai 1/(1 + penalti) dengan lima kendala keras dan enam kendala lunak berbobot. Peningkatan operator yang diuji adalah mutasi adaptif, repair operator, random immigrants, dan crossover khusus domain. Penyetelan parameter pada 54 konfigurasi menunjukkan bahwa peluang mutasi 0,01 dan seleksi turnamen paling baik. Pada 30 run, AG dengan repair (AG+R) menghasilkan jadwal valid pada seluruh run dengan rata-rata penalti {f1(ag['pen_mean'])} (SD {f1(ag['pen_sd'])}), jauh lebih baik daripada AG-UTS ({f1(uts['pen_mean'])}; hanya {uts['valid']} dari 30 run valid) dan Greedy ({f1(gr['pen_mean'])}). Namun Hill Climbing ({f1(hc['pen_mean'])}) dan Simulated Annealing ({f1(sa['pen_mean'])}) dengan anggaran evaluasi sama memperoleh penalti akhir lebih rendah secara signifikan (uji Mann-Whitney p {pv(U['Hill Climbing']['p_mw'])} dan p = {f3(U['Simulated Annealing']['p_mw'])}). Keunggulan AG+R terletak pada kecepatan mencapai jadwal valid, yaitu pada generasi pertama.", ls=1.15, after=4)
p = P("**Kata kunci:** algoritma genetika, penjadwalan kuliah, kendala lunak, repair operator, penyetelan parameter, simulated annealing", ls=1.15, indent=False, after=8)
p = doc.add_paragraph(); run(p, "Abstract", b=True, i=True); fmt(p, WD_ALIGN_PARAGRAPH.CENTER, 1.15, False, 4)
pa = doc.add_paragraph(); run(pa, f"University course timetabling is a hard combinatorial problem. This study extends a basic genetic algorithm (GA) from the midterm stage into a GA that handles soft constraints on a larger instance: 60 class sessions of the Informatics Engineering program at Universitas Palangka Raya, 20 lecturers, 10 rooms, and 60 time slots. The fitness is 1/(1 + penalty) with five hard and six weighted soft constraints. Four operator enhancements were tested and 54 parameter settings were screened. Over 30 runs, the GA with a repair operator found a valid timetable in every run (mean penalty {f1(ag['pen_mean'])}), outperforming the midterm GA ({f1(uts['pen_mean'])}, valid in {uts['valid']} of 30 runs) and a greedy heuristic ({f1(gr['pen_mean'])}). However, hill climbing ({f1(hc['pen_mean'])}) and simulated annealing ({f1(sa['pen_mean'])}) reached significantly lower final penalties under the same evaluation budget, while the GA reached feasibility far earlier.", i=True); fmt(pa, ls=1.15, after=4)
p = doc.add_paragraph(); run(p, "Keywords: ", b=True, i=True); run(p, "genetic algorithm, course timetabling, soft constraints, repair operator, parameter tuning", i=True); fmt(p, ls=1.15, indent=False, after=6)

# ================= 1 PENDAHULUAN =================
H1("1. Pendahuluan"); H2("1.1 Latar Belakang")
P("Setiap semester, perguruan tinggi harus menempatkan mata kuliah pada slot waktu dan ruang tertentu tanpa menimbulkan bentrok dosen, ruang, maupun kelompok mahasiswa. Masalah ini dikenal sebagai University Course Timetabling Problem (UCTP) dan termasuk masalah NP-complete (Even et al., 1976), sehingga ruang pencariannya tumbuh sangat cepat terhadap jumlah mata kuliah, ruang, dan slot waktu (Abdipoor et al., 2023; Bashab et al., 2023). Survei Chen et al. (2021) dan Lewis (2008) menunjukkan bahwa metaheuristik, termasuk algoritma genetika (AG), adalah pendekatan yang paling banyak dipakai untuk UCTP karena fleksibel terhadap beragam kendala.")
P("Proyek ini dikerjakan bertahap. Pada tahap UTS, AG dasar berhasil menghasilkan jadwal tanpa bentrok pada data kecil (20 sesi, 9 dosen, 5 ruang, 25 slot) pada seluruh 40 run, sehingga masalahnya belum cukup sulit untuk membedakan kualitas operator. Tahap UAS ini memperbesar skala menjadi 60 sesi, 20 dosen, dan 10 ruang, memakai nama ruang serta zona waktu pembelajaran yang sebenarnya dari jadwal kuliah Program Studi Teknik Informatika (TI) Fakultas Teknik UPR, mengoptimalkan kendala lunak, menguji peningkatan operator secara eksperimental, membandingkannya dengan metode lain, dan mengemasnya menjadi aplikasi.")
H2("1.2 Rumusan Masalah")
LST(["Bagaimana memodelkan penjadwalan 60 sesi kuliah TI dengan periode waktu 50 menit, ruang nyata, serta kendala keras dan lunak ke dalam kromosom dan fungsi fitness berbobot?",
     "Seberapa besar pengaruh ukuran populasi, peluang crossover, peluang mutasi, dan jenis seleksi terhadap kualitas jadwal?",
     "Peningkatan operator mana (mutasi adaptif, repair, random immigrants, crossover khusus domain) yang memperbaiki AG dasar?",
     "Bagaimana kinerja AG terbaik dibandingkan AG versi UTS, Hill Climbing, Simulated Annealing, dan Greedy pada anggaran evaluasi yang sama?"])
H2("1.3 Tujuan")
LST(["Merancang model data, kromosom, dan fitness berbobot untuk UCTP skala 60 sesi.", "Menyetel parameter AG melalui eksperimen terkontrol (54 konfigurasi).",
     "Menguji dua atau lebih peningkatan operator melalui eksperimen ablasi 30 run per varian.", "Membandingkan AG terbaik dengan metode lain secara statistik (rata-rata, simpangan baku, waktu, uji Mann-Whitney dan uji-t Welch).",
     "Menyediakan aplikasi Streamlit untuk mengunggah data, mengatur parameter, menjalankan AG, melihat grafik konvergensi, dan mengunduh jadwal."])
H2("1.4 Batasan Masalah")
P("Setiap sesi (satu kelas mata kuliah) dijadwalkan satu kali per minggu dalam satu blok periode berurutan sebanyak SKS-nya. Data sesi bersumber dari jadwal TI FT UPR, sedangkan kapasitas ruang dan slot yang dihindari dosen disimulasikan karena tidak tercantum pada jadwal. Seluruh operator AG ditulis sendiri tanpa pustaka AG siap pakai; NumPy hanya dipakai untuk vektorisasi perhitungan. Eksperimen dilakukan pada satu instans data.")

# ================= 2 TINJAUAN PUSTAKA =================
H1("2. Tinjauan Pustaka"); H2("2.1 University Course Timetabling Problem")
P("UCTP adalah masalah menempatkan kegiatan perkuliahan ke slot waktu dan ruang dengan memenuhi kendala keras dan, sebisa mungkin, meminimalkan pelanggaran kendala lunak (Burke & Petrovic, 2002; Schaerf, 1999). Kendala keras wajib dipenuhi agar jadwal dapat dipakai, sedangkan kendala lunak mencerminkan preferensi yang menentukan kualitas jadwal. Bashab et al. (2023) merangkum kendala, metodologi, dan benchmark UCTP, sedangkan Abdipoor et al. (2023) menyajikan tinjauan sistematis metaheuristik untuk UCTP beserta klasifikasi metode hibrida.")
H2("2.2 Algoritma Genetika dan Peningkatan Operatornya")
P("AG adalah metaheuristik berbasis populasi yang meniru seleksi alam (Holland, 1975; Goldberg, 1989). Solusi kandidat (kromosom) dievaluasi dengan fungsi fitness, lalu diperbarui melalui seleksi, crossover, mutasi, dan elitisme (Eiben & Smith, 2015). Pada seleksi roulette wheel peluang terpilih sebanding dengan fitness, sedangkan pada turnamen induk adalah yang terbaik dari k individu acak. Untuk UCTP, beberapa peningkatan lazim dipakai. **Mutasi adaptif** menyesuaikan peluang mutasi terhadap keadaan pencarian (Srinivas & Patnaik, 1994). **Random immigrants** menyisipkan individu acak untuk menjaga keragaman populasi (Grefenstette, 1992). **Repair operator** memperbaiki gen yang melanggar kendala keras, dan **crossover khusus domain** menukar kelompok gen yang bermakna, misalnya seluruh sesi satu dosen (Mahlous & Mahlous, 2023; Ombabi et al., 2025).")
H2("2.3 Metode Pembanding")
P("Hill Climbing (HC) berpindah ke tetangga yang tidak lebih buruk dan mudah terjebak optimum lokal. Simulated Annealing (SA) menerima langkah yang memburuk dengan peluang exp(−Δ/T) yang mengecil seiring penurunan suhu T (Kirkpatrick et al., 1983). Greedy membangun jadwal secara konstruktif tanpa iterasi perbaikan. Ketiganya dipilih karena sederhana, sering dipakai sebagai pembanding UCTP (Lewis, 2008), dan memiliki perilaku yang berbeda dari AG.")
H2("2.4 Penelitian Terkait")
rel = [["No", "Peneliti", "Fokus", "Relevansi bagi penelitian ini"],
 ["1", "Chen et al. (2021)", "Survei UCTP", "Metaheuristik paling populer; mendasari pemilihan AG."],
 ["2", "Chee et al. (2022)", "AG untuk UCTP dunia nyata", "Penerapan AG pada data nyata; mendasari penyetelan parameter."],
 ["3", "Abdipoor et al. (2023)", "Tinjauan sistematis metaheuristik UCTP", "Kerangka pembanding metode dan arah pengembangan."],
 ["4", "Bashab et al. (2023)", "Teknik optimasi UCTP: kendala, metodologi, benchmark", "Mendasari pemodelan kendala keras dan lunak."],
 ["5", "Mahlous & Mahlous (2023)", "AG dengan operator khusus dan repair", "Mendasari repair dan crossover khusus domain."],
 ["6", "Andriyani et al. (2024)", "AG untuk penjadwalan dosen", "Mendasari representasi gen dan fitness berbasis penalti."],
 ["7", "Ombabi et al. (2025)", "AG dengan pencarian lokal dan repair", "Mendasari usulan AG hibrida sebagai pengembangan lanjutan."],
 ["8", "Lewis (2008)", "Survei metaheuristik untuk timetabling", "Dasar pemilihan HC dan SA sebagai pembanding."],
 ["9", "Srinivas & Patnaik (1994)", "Peluang crossover dan mutasi adaptif", "Dasar mutasi adaptif."],
 ["10", "Grefenstette (1992)", "AG pada lingkungan berubah; random immigrants", "Dasar mekanisme menjaga keragaman."],
 ["11", "Kirkpatrick et al. (1983)", "Simulated annealing", "Dasar algoritma pembanding SA."]]
TBL(rel, [0.9, 3.4, 5.0, 5.7], caption="Tabel 2.1 Ringkasan penelitian terkait")
P("Berbeda dengan penelitian di atas, penelitian ini menulis seluruh operator AG dari nol, memakai data jadwal TI UPR dengan zona waktu dan ruang nyata, dan melaporkan hasil eksperimen terkontrol 30 run per metode lengkap dengan uji statistik, termasuk hasil yang tidak menguntungkan bagi AG.")

# ================= 3 PEMODELAN =================
H1("3. Pemodelan Masalah"); H2("3.1 Data dan Entitas")
P("Data dibangun dari dua jadwal TI FT UPR. Jadwal Semester Ganjil 2026/2027 memuat 49 sesi kelas TI. Tiga sesi dikeluarkan karena berpeserta kurang dari enam orang sehingga dilaksanakan secara privat sesuai keterangan jadwal (Penjaminan Mutu Perangkat Lunak, Algoritma Genetik, dan Agama Hindu/Kaharingan), dan empat mata kuliah umum (Pancasila, Agama Islam, Agama Kristen, dan Agama Katolik) dikeluarkan agar jumlah dosen tepat 20. Tersisa 42 sesi. Karena satu semester tidak cukup untuk mencapai skala 60 sesi, 18 sesi dari jadwal Semester Genap 2025/2026, yaitu seluruh kelas semester II yang juga dipakai pada UTS (Algoritma dan Pemrograman II, Struktur Data, Rekayasa Perangkat Lunak, Metode Numerik, Sistem Operasi, Kalkulus II), Statistika I, Basis Data II, dan Machine Learning, ditambahkan. Gabungan dua semester ini adalah data uji (benchmark) dan bukan jadwal operasional. Dosen yang dipakai adalah koordinator mata kuliah, seperti pada UTS.")
P("Jumlah mahasiswa pada jadwal Ganjil dicantumkan sekali untuk dua kelas (A dan B) yang berbagi baris ruang, sehingga dibagi dua (dibulatkan ke atas untuk kelas A). Kalkulus I dan Bahasa Inggris dilaksanakan sebagai satu kelas gabungan sehingga terikat pada dua kelompok mahasiswa sekaligus. Empat sesi semester VII membentuk satu kelompok.")
TBL([["Entitas", "Jumlah", "Keterangan"], ["Sesi mata kuliah", "60", "42 dari jadwal Ganjil 2026/2027, 18 dari Genap 2025/2026; SKS 2 atau 3; peserta 6 sampai 104"],
     ["Dosen", "20", "Koordinator mata kuliah; mengampu 1 sampai 6 sesi"], ["Ruang", "10", "GKTA-LT4, GKTA-LT5, FT4 sampai FT9, AUDIT, AULA FT"],
     ["Kelompok mahasiswa", str(len({g for c in mk for g in c['kelompok'].split('|')})), "Semester-kelas (I-A, I-B, ..., VII)"], ["Slot waktu", "60", "5 hari × 12 periode 50 menit; 59 slot dapat dipakai"]],
    [4, 1.8, 9.2], caption="Tabel 3.1 Skala data")
H2("3.2 Zona Waktu dan Ruang")
P("Zona waktu pembelajaran diambil dari jadwal TI: 12 periode berdurasi 50 menit mulai 07.00 sampai 17.00 (Lampiran D, Tabel D.2). Satu SKS menempati satu periode, sehingga mata kuliah 3 SKS menempati tiga periode berurutan (150 menit) dan 2 SKS dua periode (100 menit), seperti pada jadwal asli (misalnya Aljabar Linear Matriks pukul 07.00–09.30). Periode Jumat 12.00–12.50 kosong pada seluruh jadwal sumber sehingga diperlakukan sebagai periode terlarang. Nama ruang diambil dari ruang yang dipakai TI. Kapasitas ruang disimulasikan antara 40 dan 175 (Tabel D.1); kapasitas AUDIT dan AULA FT ditetapkan mengikuti jumlah mahasiswa terbesar yang tercantum pada jadwal untuk kedua ruang itu (162–172 dan 121).")
H2("3.3 Kendala Keras")
TBL([["Kode", "Kendala", "Penghitungan pelanggaran"], ["H1", "Dosen tidak mengajar di dua tempat pada waktu yang sama", "Pasangan sesi satu dosen dengan periode beririsan"],
     ["H2", "Ruang tidak dipakai dua kelas sekaligus", "Pasangan sesi pada ruang sama dengan periode beririsan"], ["H3", "Kelompok mahasiswa tidak bentrok", "Pasangan sesi satu kelompok dengan periode beririsan"],
     ["H4", "Kapasitas ruang mencukupi", "Sesi dengan peserta lebih banyak daripada kapasitas"], ["H5", "Blok waktu sah", "Sesi yang melewati batas hari (mulai + SKS > 12) atau menutupi Jumat 12.00–12.50"]],
    [1.3, 6.5, 7.2], caption="Tabel 3.2 Kendala keras")
H2("3.4 Kendala Lunak dan Pembobotan")
w = R["W_SOFT"]
TBL([["Kode", "Kendala lunak", "Penghitungan", "Bobot"], ["S1", "Preferensi waktu dosen", "Periode mengajar yang beririsan dengan slot yang dihindari dosen", w["S1"]],
     ["S2", "Tidak ada jeda panjang bagi mahasiswa", "Periode kosong antara sesi pertama dan terakhir suatu kelompok pada hari yang sama", w["S2"]],
     ["S3", "Beban harian dosen wajar", "Kelebihan beban dosen di atas 6 periode per hari", w["S3"]], ["S4", "Beban harian mahasiswa wajar", "Kelebihan beban kelompok di atas 6 periode per hari", w["S4"]],
     ["S5", "Hari kuliah ringkas", "Hari aktif dosen dan kelompok melebihi minimum ⌈total periode / 6⌉", w["S5"]], ["S6", "Penggunaan ruang efisien", "Sesi pada ruang berkapasitas lebih dari dua kali jumlah peserta", w["S6"]]],
    [1.2, 4.0, 8.3, 1.5], align=["c", "l", "l", "c"], caption="Tabel 3.3 Kendala lunak dan bobotnya")
P(f"Penalti total adalah {R['W_HARD']} × H + (3·S1 + 2·S2 + 2·S3 + 2·S4 + 2·S5 + 1·S6), dengan H = H1 + ... + H5, dan fitness = 1/(1 + penalti). Bobot kendala keras ditetapkan {R['W_HARD']} agar satu pelanggaran keras selalu lebih mahal daripada seluruh kendala lunak yang mungkin dilanggar jadwal valid. Penalti lunak terbesar yang teramati pada jadwal valid adalah {R['soft_max_all']} (seluruh run eksperimen) dan {R['soft_greedy_max']} (300 jadwal Greedy valid), keduanya jauh di bawah {R['W_HARD']}; angka ini bukan batas atas yang terbukti, tetapi memberi margin lebih dari lima kali lipat. Bobot lunak 1 sampai 3 mengurutkan kepentingan: preferensi dosen (3) dianggap paling mudah dikompromikan oleh jadwal sehingga paling dijaga, jeda, beban harian, dan hari kuliah (2) memengaruhi kenyamanan, dan efisiensi ruang (1) paling ringan. Bobot ini adalah keputusan perancang dan tidak disetel secara eksperimental.")
H2("3.5 Ruang Pencarian")
P("Setiap sesi memiliki 60 × 10 = 600 kombinasi (slot awal, ruang), sehingga ruang pencarian berukuran 600^60 ≈ 10^166,7. Ukuran ini mustahil ditelusuri menyeluruh dan jauh lebih besar daripada pada UTS (125^20 ≈ 10^41,9).")

# ================= 4 RANCANGAN =================
H1("4. Rancangan Algoritma Genetika"); H2("4.1 Representasi Kromosom")
P("Kromosom berupa 60 gen; gen ke-i berisi pasangan bilangan bulat (slot awal, ruang) untuk sesi ke-i dengan slot ∈ {0, ..., 59} (indeks = hari × 12 + periode − 1) dan ruang ∈ {0, ..., 9}. Durasi, dosen, kelompok, dan jumlah peserta diambil dari data menurut indeks gen. Encoding bilangan bulat dipertahankan dari UTS karena setiap sesi pasti ditempatkan tepat satu kali, hasil crossover dan mutasi selalu sah secara struktur, dan kromosom langsung dapat diterjemahkan menjadi jadwal. Blok yang melewati batas hari tidak dicegah oleh encoding tetapi dihukum oleh H5, sehingga AG harus menemukannya sendiri.")
H2("4.2 Operator Dasar")
TBL([["Komponen", "Rancangan", "Parameter"], ["Inisialisasi", "Slot dan ruang tiap gen acak seragam", "—"], ["Seleksi", "Turnamen atau roulette wheel", "k = 3"],
     ["Crossover", "Satu titik, uniform (peluang 0,5 per gen), atau domain", "pc"], ["Mutasi", "Mengganti (slot, ruang) suatu gen dengan nilai acak baru", "pm per gen"],
     ["Elitisme", "Dua individu terbaik disalin tanpa perubahan", "2"], ["Berhenti", "Jumlah generasi tetap", "200 (tuning: 150)"]], [3, 9, 3], caption="Tabel 4.1 Operator dasar")
H2("4.3 Peningkatan Operator")
LST(["**Mutasi adaptif (A).** Peluang mutasi efektif = min(0,3; pm × (1 + min(s, 25)/5)), dengan s jumlah generasi berturut-turut tanpa perbaikan penalti terbaik; kembali ke pm saat ada perbaikan.",
     "**Repair operator (R).** Setiap anak dengan peluang 0,3 diperbaiki: sesi diperiksa dalam urutan acak dan sesi yang sudah bebas bentrok (dosen, ruang, kelompok), berkapasitas cukup, dan berblok sah dipertahankan. Sesi lain dipindahkan ke pasangan (slot sah, ruang berkapasitas cukup) yang bebas bentrok; hingga 40 percobaan acak dan, di antara maksimal empat kandidat bebas bentrok, dipilih yang paling sedikit melanggar preferensi dosen (S1).",
     "**Random immigrants (I).** Lima persen anak pada setiap generasi diganti individu acak baru.",
     "**Crossover khusus domain (D).** Dipilih satu dosen atau satu kelompok mahasiswa secara acak; seluruh gen sesinya ditukar antara kedua induk sekaligus, sehingga rangkaian sesi satu dosen atau satu kelompok tidak terpecah."])
H2("4.4 Pseudocode")
CODE(["ALGORITMA GENETIKA-PENJADWALAN (VERSI UAS)", "1. populasi <- BANGKITKAN_ACAK(ukuran_populasi); hitung penalti dan fitness",
      "2. untuk g = 1 sampai generasi_maks:", "3.   baru <- salin ELIT individu terbaik", "4.   pm_efektif <- pm (atau ADAPTIF(pm, stagnasi) bila mutasi adaptif)",
      "5.   selama |baru| < ukuran_populasi:", "6.     induk1, induk2 <- SELEKSI(populasi)", "7.     dengan peluang pc: anak1, anak2 <- CROSSOVER(induk1, induk2)",
      "8.     MUTASI(anak, pm_efektif)", "9.     dengan peluang p_repair: anak <- REPAIR(anak)", "10.    tambahkan anak ke baru",
      "11.  ganti sebagian anak dengan individu acak (random immigrants)", "12.  populasi <- baru; evaluasi; perbarui kromosom terbaik",
      "13. kembalikan kromosom terbaik"])
H2("4.5 Diagram Alir")
FIG("diagram_alir.png", 7.2, "Gambar 4.1 Diagram alir AG versi UAS")

# ================= 5 IMPLEMENTASI =================
H1("5. Implementasi"); H2("5.1 Lingkungan dan Struktur Kode")
P("Sistem ditulis dengan Python 3.12. Operator seleksi, crossover, mutasi, repair, dan loop evolusi ditulis sendiri; NumPy dipakai untuk menghitung fitness seluruh populasi sekaligus agar eksperimen ribuan run dapat dijalankan pada satu core, dan Pandas, Matplotlib, SciPy, serta OpenPyXL dipakai untuk pengolahan hasil, grafik, uji statistik, dan ekspor Excel. Tidak ada pustaka AG siap pakai.")
TBL([["Berkas / folder", "Fungsi"], ["data/", "matkul.csv, dosen.csv, ruang.csv, slot_waktu.csv"], ["ga/data.py, ga/fitness.py", "Struktur masalah dan fitness (H1–H5, S1–S6)"],
     ["ga/operators.py, ga/engine.py", "Seleksi, crossover, mutasi, repair; loop evolusi, mutasi adaptif, immigrants"], ["ga/baselines.py", "Hill Climbing, Simulated Annealing, Greedy"],
     ["run_uas.py, analyze.py", "Eksperimen (tuning, ablasi, perbandingan); tabel, uji statistik, grafik, jadwal terbaik"], ["app.py", "Aplikasi Streamlit"], ["tests/test_uas.py", "11 unit test"], ["hasil/", "CSV, Excel, grafik, ringkasan JSON"]],
    [5.5, 9.5], caption="Tabel 5.1 Struktur repositori")
H2("5.2 Potongan Kode Penting")
P("Kode 5.1 menunjukkan penghitungan kendala keras dan fitness secara vektor (ga/fitness.py, diringkas).", indent=True, keep=True)
CODE(["def evaluate(pb, slot, room):          # slot, room: (P, 60)", "    end = slot + pb.L[None]", "    ov = lambda I, J: (slot[:, I] < end[:, J]) & (slot[:, J] < end[:, I])",
      "    H1 = ov(pb.LI, pb.LJ).sum(1)                       # dosen", "    H3 = ov(pb.GI, pb.GJ).sum(1)                       # kelompok",
      "    H2 = (ov(pb.PI, pb.PJ) & (room[:, pb.PI] == room[:, pb.PJ])).sum(1)   # ruang", "    H4 = (pb.stu[None] > pb.cap[room]).sum(1)          # kapasitas",
      "    ...                                                # H5 dan S1..S6", "    pen = W_HARD * H + S", "    return {..., 'fit': 1.0 / (1.0 + pen)}"])
P("Kode 5.2 menunjukkan crossover khusus domain dan mutasi (ga/operators.py).", keep=True)
CODE(["def mask_domain(pb, n, rng):", "    return ~pb.ent[rng.integers(0, len(pb.ent), n)]   # satu dosen / kelompok dipertukarkan", "",
      "def crossover(pb, kind, ps, pr, qs, qr, rng):", "    m = MASKS[kind](pb, len(ps), rng)", "    return (np.where(m, ps, qs), np.where(m, pr, qr)), (np.where(m, qs, ps), np.where(m, qr, pr))", "",
      "def mutate(pb, slot, room, pm, rng):", "    mk = rng.random(slot.shape) < pm", "    return (np.where(mk, rng.integers(0, NSLOT, slot.shape), slot),", "            np.where(mk, rng.integers(0, pb.nr, room.shape), room))"])
P("Kode 5.3 menunjukkan inti repair (ga/operators.py, diringkas).", keep=True)
CODE(["for i in rng.permutation(pb.n):", "    if _ok(pb, i, slot[i], room[i]) and free(i, slot[i], room[i]): put(i, slot[i], room[i])", "    else: pending.append(i)          # sesi bentrok / tidak sah",
      "for i in pending:", "    # coba hingga 40 (slot, ruang) acak; ambil <= 4 yang bebas bentrok, pilih S1 terkecil", "    ..."])
H2("5.3 Pengujian Unit")
P("Berkas tests/test_uas.py memuat 11 unit test yang seluruhnya lulus: skala data (60 sesi, 20 dosen, 10 ruang); jadwal valid memiliki H = 0 dan fitness = 1/(1 + penalti); tiap kendala H1 sampai H5 terdeteksi pada kromosom yang sengaja dirusak; crossover mempertahankan gen kedua induk untuk ketiga jenis crossover; mutasi dengan pm = 0 tidak mengubah kromosom; seleksi mengembalikan indeks yang sah; repair menurunkan pelanggaran keras kromosom acak menjadi nol; hasil reproduksibel untuk seed yang sama dan fitness terbaik tidak pernah menurun berkat elitisme; serta Greedy menghasilkan jadwal valid dan HC memakai anggaran evaluasi yang diminta.")
H2("5.4 Aplikasi")
P("Aplikasi app.py (Streamlit) memuat data bawaan atau berkas CSV yang diunggah, menyediakan pengaturan ukuran populasi, generasi, pc, pm, jenis seleksi dan crossover, mutasi adaptif, peluang repair, serta random immigrants, lalu menampilkan metrik (fitness, pelanggaran keras, penalti lunak, generasi valid pertama, waktu), grafik konvergensi penalti, tabel hari × periode, daftar sesi, dan tombol unduh Excel dan CSV. Aplikasi memakai modul ga/ yang sama dengan eksperimen.")

# ================= 6 HASIL =================
H1("6. Hasil dan Pembahasan"); H2("6.1 Skenario Eksperimen")
P(f"Eksperimen terdiri atas tiga tahap. (1) **Penyetelan parameter**: 54 konfigurasi (populasi 50/100/200, pc 0,6/0,8/0,9, pm 0,01/0,05/0,1, seleksi turnamen/roulette) × 5 run (seed 1001–1005) × 150 generasi, dengan crossover uniform dan tanpa peningkatan. (2) **Ablasi**: konfigurasi terbaik tahap 1 ({A['pop']} individu, pc {f1(A['pc'])}, pm {f2(A['pm'])}, seleksi turnamen, {A['gens']} generasi) dijalankan tanpa dan dengan tiap peningkatan (A, R, I, D) serta gabungan keempatnya (ARID), masing-masing 30 run (seed 1–30). (3) **Perbandingan**: varian AG terbaik dari tahap 2 dibandingkan dengan AG-UTS (populasi 100, pc 0,8, pm 0,05, turnamen, uniform, elitisme 2, tanpa peningkatan), HC, SA, dan Greedy, 30 run (seed 1–30). Metaheuristik diberi anggaran {n0(R['E'])} evaluasi fitness yang sama; HC dan SA mengevaluasi 20 tetangga per iterasi (2.010 iterasi), SA memakai suhu awal 300, suhu akhir 0,5, dan pendinginan geometrik. Greedy tidak beriterasi dan hanya dijalankan satu kali per seed dengan derau acak pada urutan sesi. Metrik utama adalah penalti akhir (makin kecil makin baik).")
H2("6.2 Hasil Penyetelan Parameter")
rows = [["Populasi", "pc", "pm", "Seleksi", "Penalti rata-rata", "Median", "Run valid (dari 5)"]]
for r in R["tuning_top"]: rows.append([r["pop"], f1(r["pc"]), f2(r["pm"]), "Turnamen" if r["seleksi"] == "tournament" else "Roulette", f1(r["pen_rata"]), f1(r["pen_med"]), r["valid"]])
rows.append(["...", "", "", "", "", "", ""])
for r in R["tuning_bottom"]: rows.append([r["pop"], f1(r["pc"]), f2(r["pm"]), "Turnamen" if r["seleksi"] == "tournament" else "Roulette", n0(r["pen_rata"]) if r["pen_rata"] > 999 else f1(r["pen_rata"]), n0(r["pen_med"]), r["valid"]])
TBL(rows, [1.9, 1.3, 1.3, 2.2, 3.1, 2.3, 2.9], align=["c"] * 7, caption="Tabel 6.1 Delapan konfigurasi terbaik dan tiga terburuk (rata-rata penalti pada 5 run, 150 generasi)")
M, Md = R["tuning_marginal"], R["tuning_marginal_med"]
P(f"Hanya {R['tuning_valid_runs']} dari {R['tuning_runs']} run penyetelan yang menghasilkan jadwal valid, semuanya pada pm = 0,01 (32 dengan seleksi turnamen dan 11 dengan roulette), sehingga rata-rata penalti didominasi oleh pelanggaran keras (bobot {R['W_HARD']}). Pengaruh terbesar berasal dari **peluang mutasi**: rata-rata penalti pada pm 0,01, 0,05, dan 0,1 masing-masing {n0(M['pm']['0.01'])}, {n0(M['pm']['0.05'])}, dan {n0(M['pm']['0.1'])}. Alasannya, dengan 60 gen, pm = 0,05 mengubah rata-rata tiga gen per anak sehingga solusi yang hampir valid cepat rusak kembali. **Seleksi turnamen** jauh lebih baik daripada roulette (rata-rata {n0(M['seleksi']['tournament'])} berbanding {n0(M['seleksi']['roulette'])}), sejalan dengan temuan UTS; dugaan kami, fitness 1/(1 + penalti) pada populasi acak berada pada rentang sangat sempit sehingga tekanan seleksi roulette lemah (dugaan ini tidak diuji terpisah). **Ukuran populasi** 100 dan 200 lebih baik daripada 50 (median {n0(Md['pop']['100'])}, {n0(Md['pop']['200'])}, dan {n0(Md['pop']['50'])}), sedangkan **pc** berpengaruh kecil (rata-rata {n0(M['pc']['0.6'])}, {n0(M['pc']['0.8'])}, dan {n0(M['pc']['0.9'])}; tiga konfigurasi terbaik hanya berbeda pada pc). Konfigurasi terbaik adalah populasi 200, pc 0,8, pm 0,01, turnamen (rata-rata penalti {f1(R['tuning_top'][0]['pen_rata'])}, valid pada 5 dari 5 run). Karena pm = 0,01 adalah nilai terendah pada grid, nilai optimum bisa saja berada di bawahnya; hal ini tidak diuji.")
FIG("tuning_marginal.png", 15, "Gambar 6.1 Rata-rata penalti akhir (skala logaritmik) menurut tiap parameter pada 270 run penyetelan")
H2("6.3 Hasil Ablasi Peningkatan Operator")
rows = [["Varian", "Run valid", "Penalti rata-rata ± SD", "Min–maks", "Generasi valid pertama", "Waktu (detik)"]]
for k, v in ab.items(): rows.append([k, f"{v['valid']}/30", f"{f1(v['pen_mean'])} ± {f1(v['pen_sd'])}", f"{int(v['pen_min'])}–{int(v['pen_max'])}", f1(v["fv_mean"]), f1(v["time_mean"])])
TBL(rows, [2.9, 1.8, 3.6, 2.0, 2.9, 1.8], align=["l", "c", "c", "c", "c", "c"], caption="Tabel 6.2 Hasil ablasi (30 run per varian; A = mutasi adaptif, R = repair, I = random immigrants, D = crossover domain)")
P(f"Seluruh varian menghasilkan jadwal valid pada 30 dari 30 run karena konfigurasi dasar sudah disetel. Perbedaan terletak pada penalti lunak. **Repair (R) adalah satu-satunya peningkatan yang jelas membantu**: penalti turun dari {f1(ab['AG-dasar']['pen_mean'])} menjadi {f1(ab['AG+R']['pen_mean'])}, dan jadwal valid sudah ada pada generasi pertama dibandingkan generasi ke-{f1(ab['AG-dasar']['fv_mean'])} tanpa repair, dengan konsekuensi waktu komputasi sekitar {f1(ab['AG+R']['time_mean']/ab['AG-dasar']['time_mean'])} kali lipat. **Random immigrants** hampir tidak berpengaruh ({f1(ab['AG+I']['pen_mean'])}). **Mutasi adaptif** dan **crossover domain** justru memperburuk hasil ({f1(ab['AG+A']['pen_mean'])} dan {f1(ab['AG+D']['pen_mean'])}), dan gabungan keempatnya ({f1(ab['AG+ARID']['pen_mean'])}) lebih buruk daripada R saja. Dugaan kami, mutasi adaptif menaikkan pm hingga lima kali lipat saat stagnasi sehingga mendekati pm = 0,05 yang buruk pada penyetelan, dan crossover domain memindahkan seluruh blok sesi satu dosen atau kelompok sehingga merusak penempatan yang sudah baik; kami tidak menguji penjelasan ini secara terpisah. Berdasarkan hasil ini, **AG+R** ditetapkan sebagai AG terbaik.")
FIG("ablasi.png", 11.5, "Gambar 6.2 Penalti akhir tiap varian AG (rata-rata ± SD, skala logaritmik)")
FIG("konvergensi_ablasi.png", 13.5, "Gambar 6.3 Konvergensi rata-rata penalti terbaik tiap varian AG")
H2("6.4 Perbandingan dengan Metode Lain")
rows = [["Metode", "Run valid", "Penalti rata-rata", "SD", "Min–maks", "Evaluasi hingga valid pertama*", "Waktu (detik)"]]
stepof = {ref: A["pop"], "AG-UTS": 100, "Hill Climbing": 20, "Simulated Annealing": 20, "Greedy": 1}
for k, v in B.items():
    ev = "—" if v["fv_mean"] != v["fv_mean"] else n0((v["fv_mean"] + (1 if k in (ref, "AG-UTS") else 0)) * stepof[k] if k != "Greedy" else 1)
    rows.append([k, f"{v['valid']}/30", f1(v["pen_mean"]), f1(v["pen_sd"]), f"{int(v['pen_min'])}–{int(v['pen_max'])}", ev, f2(v["time_mean"])])
TBL(rows, [3.7, 1.6, 2.3, 1.4, 2.0, 2.6, 1.9], align=["l", "c", "c", "c", "c", "c", "c"], caption="Tabel 6.3 Perbandingan metode (30 run; anggaran 40.200 evaluasi untuk metaheuristik)")
P("*Rata-rata hanya atas run yang valid, dalam jumlah evaluasi fitness. Untuk AG, nilainya (generasi + 1) × ukuran populasi; untuk HC dan SA, jumlah iterasi × 20.", ls=1.0, indent=False, after=8)
rows = [["Metode", "S1", "S2", "S3", "S4", "S5", "S6"]]
for k, v in B.items(): rows.append([k] + [f2(v[s]) for s in ["S1", "S2", "S3", "S4", "S5", "S6"]])
TBL(rows, [4.2, 1.8, 1.8, 1.8, 1.8, 1.8, 1.8], align=["l"] + ["c"] * 6, caption="Tabel 6.4 Rata-rata pelanggaran tiap kendala lunak (tanpa bobot)")
P(f"Hasilnya tidak sepenuhnya menguntungkan AG. **AG+R jauh lebih baik daripada AG-UTS dan Greedy**: AG-UTS hanya valid pada {uts['valid']} dari 30 run (rata-rata penalti {n0(uts['pen_mean'])}), padahal pada data UTS seluruh 40 run valid, yang menegaskan bahwa data 60 sesi memang jauh lebih sulit. Greedy selalu valid dan sangat cepat ({f2(gr['time_mean'])} detik), tetapi penaltinya {f1(gr['pen_mean'])}, terutama karena hari kuliah berlebih (S5 = {f1(gr['S5'])}). Sebaliknya, **HC ({f1(hc['pen_mean'])}) dan SA ({f1(sa['pen_mean'])}) mengungguli AG+R ({f1(ag['pen_mean'])})** pada anggaran evaluasi yang sama, dan waktunya pun lebih singkat ({f1(hc['time_mean'])} dan {f1(sa['time_mean'])} detik berbanding {f1(ag['time_mean'])} detik). Perbedaan terbesar ada pada S5 dan S6 (hari kuliah dan efisiensi ruang): AG+R rata-rata {f1(ag['S5'])} dan {f1(ag['S6'])}, sedangkan HC {f1(hc['S5'])} dan {f1(hc['S6'])}. Keunggulan AG+R ada pada **kecepatan mencapai jadwal valid**, yaitu pada generasi pertama (sekitar {n0((ag['fv_mean']+1)*A['pop'])} evaluasi), sedangkan HC dan SA memerlukan rata-rata {n0(hc['fv_mean']*20)} dan {n0(sa['fv_mean']*20)} evaluasi. Penjelasan yang masuk akal, meski tidak diuji, adalah bahwa kendala keras pada data ini mudah diperbaiki oleh repair, tetapi tahap penghalusan kendala lunak lebih cocok untuk pencarian lokal yang mengubah satu gen setiap langkah daripada untuk crossover dan mutasi dengan pm 0,01 pada populasi yang sudah mirip satu sama lain. Hasil ini sejalan dengan arah penelitian yang memadukan AG dengan pencarian lokal (Ombabi et al., 2025).")
P("Perlu dicatat bahwa perbandingan waktu tidak sepenuhnya adil: seluruh metaheuristik memakai evaluasi fitness yang divektorkan dengan NumPy, sedangkan repair berjalan sebagai kode Python biasa sehingga memperlambat AG+R.")
FIG("konvergensi.png", 14, "Gambar 6.4 Konvergensi rata-rata penalti terbaik pada 30 run (sumbu y logaritmik)")
FIG("boxplot_perbandingan.png", 14, "Gambar 6.5 Sebaran penalti lunak pada jadwal valid tiap metode (AG-UTS hanya 5 jadwal valid)")
H2("6.5 Uji Statistik")
rows = [["AG+R dibandingkan dengan", "Selisih rata-rata penalti", "Mann-Whitney U", "p (Mann-Whitney)", "t (Welch)", "p (uji-t)"]]
for k, v in U.items(): rows.append([k, f1(v["mean_diff"]).replace("-", "−"), f1(v["U"]), pv(v["p_mw"]), f2(v["t"]).replace("-", "−"), pv(v["p_t"])])
TBL(rows, [4.0, 2.7, 2.2, 2.4, 1.8, 1.9], align=["l"] + ["c"] * 5, caption="Tabel 6.5 Uji statistik penalti akhir (30 run per metode; selisih negatif berarti AG+R lebih baik)")
P(f"Uji Mann-Whitney U (uji jumlah peringkat Wilcoxon untuk sampel independen; Mann & Whitney, 1947; Wilcoxon, 1945) dan uji-t Welch memberi kesimpulan yang sama. AG+R lebih baik daripada AG-UTS dan Greedy (p < 0,001), tetapi lebih buruk daripada HC (p < 0,001; selisih {f1(U['Hill Climbing']['mean_diff'])} poin penalti) dan daripada SA (p = {f3(U['Simulated Annealing']['p_mw'])}; selisih {f1(U['Simulated Annealing']['mean_diff'])} poin). Dengan koreksi Bonferroni untuk empat pembandingan (α = 0,0125), keempat perbedaan tetap signifikan, meskipun perbedaan terhadap SA tipis. Satuan analisis adalah run dengan seed berbeda pada satu instans data, sehingga kesimpulan hanya berlaku untuk instans ini.")
H2("6.6 Jadwal Terbaik")
J = R["jadwal_terbaik"]
P(f"Jadwal terbaik berasal dari run AG+R dengan penalti terendah ({J['S']}): H = 0, S1 = {J['S1']}, S2 = {J['S2']}, S3 = {J['S3']}, S4 = {J['S4']}, S5 = {J['S5']}, S6 = {J['S6']}, fitness {f3(J['fit'])}. Jadwal diekspor ke hasil/jadwal_terbaik.xlsx (sheet Daftar Sesi, Hari x Periode, dan satu sheet per kelompok mahasiswa) dan hasil/jadwal_terbaik.csv; Lampiran E memuat daftar lengkap 60 sesinya. Tidak ada preferensi dosen yang dilanggar dan tidak ada jeda kosong pada kelompok mahasiswa; penalti tersisa berasal dari hari kuliah yang melebihi minimum dan beberapa kelas kecil yang menempati ruang besar.")
H2("6.7 Keterbatasan")
LST(["Kapasitas ruang dan preferensi dosen disimulasikan, dan data menggabungkan dua semester (42 sesi Ganjil, 18 sesi Genap) sehingga bukan jadwal operasional.",
     "Eksperimen memakai satu instans data; hasil perbandingan metode belum tentu berlaku pada instans lain.", "Penyetelan hanya 5 run per konfigurasi, 150 generasi, dan pm = 0,01 berada di batas bawah grid.",
     "Bobot kendala lunak adalah keputusan perancang dan tidak disetel; peringkat metode dapat berubah pada bobot lain.", "Penjelasan tentang penyebab perbedaan kinerja operator bersifat dugaan dan belum diuji dengan eksperimen tambahan.",
     "Perbandingan waktu dipengaruhi perbedaan implementasi (vektor NumPy dan Python biasa).", "Antarmuka Streamlit belum diuji secara otomatis; yang diuji adalah modul AG yang dipakainya."])

# ================= 7 KESIMPULAN =================
H1("7. Kesimpulan dan Saran")
LST([f"Penjadwalan 60 sesi TI dimodelkan dengan kromosom 60 gen (slot, ruang), periode 50 menit sesuai jadwal TI, lima kendala keras, enam kendala lunak berbobot, dan fitness 1/(1 + penalti) dengan bobot keras {R['W_HARD']}.",
     f"Penyetelan 54 konfigurasi menunjukkan pm = 0,01 dan seleksi turnamen paling baik; konfigurasi terbaik adalah populasi 200, pc 0,8, pm 0,01.",
     f"Dari empat peningkatan, hanya repair operator yang memperbaiki AG (penalti {f1(ab['AG-dasar']['pen_mean'])} menjadi {f1(ab['AG+R']['pen_mean'])}, jadwal valid sejak generasi pertama); mutasi adaptif dan crossover domain justru memperburuk hasil.",
     f"AG+R jauh lebih baik daripada AG-UTS (valid {uts['valid']}/30) dan Greedy, tetapi pada anggaran evaluasi yang sama Hill Climbing dan Simulated Annealing memperoleh penalti akhir lebih rendah secara signifikan; keunggulan AG+R adalah kecepatan mencapai jadwal valid.",
     "Aplikasi Streamlit dan seluruh kode, data, serta skrip eksperimen yang dapat direproduksi telah disediakan."])
P("**Saran.** (1) Membangun AG hibrida (memetik) dengan pencarian lokal pada tahap penghalusan kendala lunak. (2) Memperluas grid pm di bawah 0,01 dan menyetel bobot kendala lunak. (3) Menguji lebih dari satu instans data, termasuk data jadwal nyata dengan kapasitas ruang dan preferensi dosen yang sebenarnya. (4) Menguji secara terpisah penyebab menurunnya kinerja mutasi adaptif dan crossover domain.")

# ================= PUSTAKA =================
H1("Daftar Pustaka")
refs = ["Abdipoor, S., Yaakob, R., Goh, S. L., & Abdullah, S. (2023). Meta-heuristic approaches for the university course timetabling problem. Intelligent Systems with Applications, 19, 200253.",
 "Andriyani, F., Adnandi, M. A., & Maulana, I. (2024). Inovasi dalam penjadwalan dosen di institusi perguruan tinggi dengan algoritma genetika. JoiTechs (Journal of Information Technology and Computer Science), 1(2), 26–32. https://jurnal.uym.ac.id/index.php/JoiTechs/article/download/463/242",
 "Bashab, A., Ibrahim, A. O., Tarigo Hashem, I. A., Aggarwal, K., Mukhlif, F., Ghaleb, F. A., & Abdelmaboud, A. (2023). Optimization techniques in university timetabling problem: Constraints, methodologies, benchmarks, and open issues. Computers, Materials & Continua, 74(3), 6461–6484. https://doi.org/10.32604/cmc.2023.034051",
 "Burke, E. K., & Petrovic, S. (2002). Recent research directions in automated timetabling. European Journal of Operational Research, 140(2), 266–280.",
 "Chee, H. W., Goh, S. L., & Juis, J. L. (2022). A genetic algorithm for the real-world university course timetabling problem. 2022 IEEE 18th International Colloquium on Signal Processing & Applications (CSPA 2022). Selangor, Malaysia. https://eprints.ums.edu.my/id/eprint/33870",
 "Chen, M. C., Sze, S. N., Goh, S. L., Sabar, N. R., & Kendall, G. (2021). A survey of university course timetabling problem: Perspectives, trends and opportunities. IEEE Access, 9, 106515–106529. https://ieeexplore.ieee.org/document/9499056",
 "Eiben, A. E., & Smith, J. E. (2015). Introduction to evolutionary computing (2nd ed.). Springer.",
 "Even, S., Itai, A., & Shamir, A. (1976). On the complexity of timetable and multicommodity flow problems. SIAM Journal on Computing, 5(4), 691–703.",
 "Goldberg, D. E. (1989). Genetic algorithms in search, optimization, and machine learning. Addison-Wesley.",
 "Grefenstette, J. J. (1992). Genetic algorithms for changing environments. In R. Männer & B. Manderick (Eds.), Parallel problem solving from nature 2 (pp. 137–144). North-Holland.",
 "Holland, J. H. (1975). Adaptation in natural and artificial systems. University of Michigan Press.",
 "Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. Science, 220(4598), 671–680.",
 "Lewis, R. (2008). A survey of metaheuristic-based techniques for university timetabling problems. OR Spectrum, 30(1), 167–190.",
 "Mahlous, A. R., & Mahlous, H. (2023). Student timetabling genetic algorithm accounting for student preferences. PeerJ Computer Science, 9, e1200. https://doi.org/10.7717/peerj-cs.1200",
 "Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. The Annals of Mathematical Statistics, 18(1), 50–60.",
 "Ombabi, A. H., Ali, M. B., Hamza, M. E. A., & Ahmed, A. H. I. (2025). An enhanced metaheuristic framework for timetable generation using genetic algorithm and local search. Al-Butana Journal of Applied Science, (17), 31–53. https://ojs.albutana.edu.sd/index.php/jas/article/view/231",
 "Schaerf, A. (1999). A survey of automated timetabling. Artificial Intelligence Review, 13(2), 87–127.",
 "Srinivas, M., & Patnaik, L. M. (1994). Adaptive probabilities of crossover and mutation in genetic algorithms. IEEE Transactions on Systems, Man, and Cybernetics, 24(4), 656–667.",
 "Wilcoxon, F. (1945). Individual comparisons by ranking methods. Biometrics Bulletin, 1(6), 80–83."]
for r in refs:
    p = doc.add_paragraph(); run(p, r); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1); fmt(p, ls=1.15, indent=False, after=6); p.paragraph_format.first_line_indent = Cm(-1)

# ================= LAMPIRAN =================
doc.add_page_break(); H1("Lampiran")
H2("Lampiran A. Tautan Repositori")
P("Repositori kode dan data: https://github.com/OkitaUwU/Kelompok-7-Algoritma-Genetik. Dosen pengampu ditambahkan sebagai kolaborator (noverara@gmail.com). Cara menjalankan tercantum pada README.md.", indent=False)
H2("Lampiran B. Pembagian Tugas Anggota")
TBL([["Peran", "Tanggung jawab utama", "Anggota (nama – NIM)"], ["Ketua / Analis Masalah", "Memodelkan kendala, menyusun data, mengatur jadwal kelompok", "Bintang Saputra Kahaya – 2430205030033"],
     ["Programmer Inti AG", "Representasi kromosom, operator genetika, loop evolusi", "Khairullah – 2430305030012"], ["Programmer Fitness & Validasi", "Fungsi fitness, pengecekan bentrok, unit test", "Jeremy Michael – 2430105030010"],
     ["Analis Eksperimen", "Skenario uji, pengolahan hasil, grafik konvergensi", "Regio Gatang Akar – 2430205030006"], ["Penulis & Presenter", "Laporan, slide, video demo, dokumentasi README", "Rio Devasya – 2430205030020"]],
    [3.8, 6.0, 5.2], caption="Tabel B.1 Pembagian peran kelompok (sama seperti UTS)")
H2("Lampiran C. Data Mata Kuliah")
rows = [["No", "Kode", "Mata kuliah", "Singk.", "Dosen (koordinator)", "Sem", "Kls", "SKS", "Peserta"]]
for c in mk: rows.append([int(c["id"]) + 1, c["kode"], c["nama"], c["singkatan"], c["dosen"].split(",")[0], c["semester"], c["kelas"], c["sks"], c["peserta"]])
TBL(rows, [0.8, 2.0, 4.1, 1.5, 3.2, 0.9, 0.9, 0.8, 1.2], size=8, align=["c", "l", "l", "l", "l", "c", "c", "c", "c"], caption="Tabel C.1 Data 60 sesi mata kuliah (data/matkul.csv; gelar dosen tidak ditampilkan)")
H2("Lampiran D. Ruang, Zona Waktu, dan Preferensi Dosen")
TBL([["Ruang", "Kapasitas (simulasi)"]] + [[r["ruang"], r["kapasitas"]] for r in rg], [5, 4], align=["l", "c"], caption="Tabel D.1 Ruang (data/ruang.csv)")
TBL([["Periode", "Mulai", "Selesai", "Catatan"]] + [[s["periode"], s["mulai"], s["selesai"], s["catatan"]] for s in sl], [2, 2.5, 2.5, 7], align=["c", "c", "c", "l"], caption="Tabel D.2 Zona waktu pembelajaran (data/slot_waktu.csv)")
TBL([["Dosen", "Slot yang dihindari (hari:periode)"]] + [[d["dosen"], d["hindari"].replace("Sen", "Senin").replace("Sel", "Selasa").replace("Rab", "Rabu").replace("Kam", "Kamis").replace("Jum", "Jumat")] for d in ds], [8.5, 6.5], align=["l", "l"], size=9, caption="Tabel D.3 Slot yang dihindari dosen (simulasi, data/dosen.csv)")
H2("Lampiran E. Jadwal Terbaik (AG+R)")
rows = [["No", "Hari", "Waktu", "Mata kuliah (kelas)", "Ruang"]]
for n, r in enumerate(jd, 1): rows.append([n, r["Hari"], f"{r['Mulai']}–{r['Selesai']}", f"{r['Singkatan']} ({r['Semester']}-{r['Kelas']})", r["Ruang"]])
TBL(rows, [1.0, 2.2, 3.0, 6.0, 2.8], size=9, align=["c", "l", "c", "l", "l"], caption="Tabel E.1 Jadwal terbaik, diurutkan menurut hari dan waktu")
doc.save(f"{ROOT}/laporan/Laporan_UAS_Kelompok7_Algoritma_Genetik.docx"); print("ok")
