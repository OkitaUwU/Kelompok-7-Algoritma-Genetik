"""Membangun berkas data/ (matkul, dosen, ruang, slot_waktu) dari jadwal TI FT UPR.
Sumber: Jadwal Kuliah Ganjil 2026/2027 (42 sesi) + Genap 2025/2026 (18 sesi) = 60 sesi.
Kapasitas ruang dan slot yang dihindari dosen disimulasikan (tidak ada di jadwal)."""
import csv, random, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"); os.makedirs(D, exist_ok=True)
F="Felicia Sylviana, S.T., M.M."; E="Enny Dwi Oktaviani, S.Kom., M.Kom."; W="Widiatry, S.T., M.T."
EF="Efrans Christian, S.T., M.T."; J="Drs. Jadiaman Parhusip, M. Kom."; R="Rony Teguh, S.Kom., M.T., Ph.D."
AB="Abertun Sagit Sahay, S.T., M.Eng."; N="Nahumi Nugrahaningsih, S.T., M.T., Ph.D."; SG="Septian Geges, S.Kom., M.Kom."
DV="Devi Karolita, S.Kom., M.Kom., Ph.D."; LI="Licantik, S.Kom., M.Kom."; AG="Agus Sehatman Saragih, S.T., M.Eng."
AR="Ariesta Lestari, S.Kom., M.Cs., Ph.D."; RP="Ressa Priskila, S.T., M.T."; DR="Deddy Ronaldo, S.T., M.T."
NK="Novera Kristianti, S.T., M.T."; MR="Muhammad Rezeki, S.Pd.I., M.Pd"; TL="Tomas Leonardo, S.T., M.T.I."
LH="Liyando Hermawan Hasibuan, S.T., M.Kom."; NN="Nova Noor Kamala Sari, S.T., M.Kom."
G,H="Ganjil 2026/2027","Genap 2025/2026"
def pair(kode,nama,ab,sem,sks,dA,pA,dB,pB,src):
    return [(kode,nama,ab,dA,sem,"A",sks,pA,f"{sem}-A",src),(kode,nama,ab,dB,sem,"B",sks,pB,f"{sem}-B",src)]
C=[]
C+=pair("1DCP171030","Aljabar Linear Matriks","AlMat","I",3,F,47,E,46,G)
C+=pair("1DCP541030","Logika Diskrit","LogDis","I",3,W,48,EF,48,G)
C+=pair("1DCP561030","Arsitektur dan Organisasi Komputer","AOK","I",3,J,46,R,45,G)
C+=pair("1DCP081032","Algoritma dan Pemrograman I","AP1","I",3,W,46,AB,46,G)
C+=pair("1DCP531030","Pengantar Teknik Informatika","PTI","I",3,F,47,J,46,G)
C+=pair("1DCP111032","Sistem Digital","SisDig","I",3,N,47,SG,46,G)
C+=[("1DCP051020","Kalkulus I","Kalk1",AB,"I","A+B",2,95,"I-A|I-B",G)]
C+=pair("1DCP213032","Pemrograman Berorientasi Objek","PBO","III",3,W,47,EF,46,G)
C+=pair("1DCP223030","Interaksi Manusia dan Komputer","IMK","III",3,DV,47,LI,47,G)
C+=pair("1DCP913030","Kompleksitas Algoritma","KompAlg","III",3,AG,48,AR,47,G)
C+=pair("1DCP623030","Kecerdasan Buatan","KB","III",3,AR,47,R,47,G)
C+=pair("1DCP571032","Basis Data I","BD1","III",3,DV,47,EF,46,G)
C+=pair("1DCP313032","Jaringan Komputer","JarKom","III",3,AG,47,SG,47,G)
C+=[("1DCP523020","Bahasa Inggris","BIng",MR,"III","A+B",2,91,"III-A|III-B",G)]
C+=pair("1DCP206020","Metodologi Penelitian","MetPen","V",3,F,42,DV,42,G)
C+=pair("1DCP946030","Analisis dan Desain Perangkat Lunak","ADPL","V",3,RP,40,DR,39,G)
C+=pair("1DCP905030","Keamanan Data dan Informasi","KDI","V",3,AG,6,SG,6,G)
C+=pair("1DCP925032","Pengolahan Citra Digital","PCD","V",3,DR,44,N,44,G)
C+=pair("1DCP855030","Jaringan Syaraf Tiruan","JST","V",3,SG,42,N,41,G)
C+=pair("1DCP685032","Data Mining","DM","V",3,N,43,EF,43,G)
for k,n,a,d,p in [("1DCP727030","Requirement Engineering","RE",RP,102),("1DCP737030","Administrasi Basis Data","ADB",DV,104),
                  ("1DCP987030","Visualisasi Data","VisDat",AR,99),("1DCP707030","Deep Learning","DL",NK,35)]:
    C.append((k,n,a,d,"VII","-",3,p,"VII",G))
C+=pair("1DCP092032","Algoritma dan Pemrograman II","AP2","II",3,EF,49,AG,48,H)
C+=pair("1DCP182032","Struktur Data","SD","II",3,W,48,TL,49,H)
C+=pair("1DCP842030","Rekayasa Perangkat Lunak","RPL","II",3,W,50,DV,49,H)
C+=pair("1DCP552030","Metode Numerik","MetNum","II",3,F,50,LH,49,H)
C+=pair("1DCP282030","Sistem Operasi","SO","II",3,J,49,LI,48,H)
C+=pair("1DCP062020","Kalkulus II","Kalk2","II",2,AB,50,LH,50,H)
C+=pair("1DCP174030","Statistika I","Stat","IV",3,W,44,F,42,H)
C+=pair("1DCP404032","Basis Data II","BD2","IV",3,DV,46,NK,41,H)
C+=pair("1DCP436030","Machine Learning","ML","VI",3,NK,43,NN,44,H)
assert len(C)==60 and len({c[3] for c in C})==20, (len(C), len({c[3] for c in C}))
with open(f"{D}/matkul.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["id","kode","nama","singkatan","dosen","semester","kelas","sks","peserta","kelompok","sumber"])
    for i,c in enumerate(C): w.writerow([i]+list(c))
caps=[("GKTA-LT4",60),("GKTA-LT5",60),("FT4",50),("FT5",50),("FT6",55),("FT7",45),("FT8",40),("FT9",40),("AUDIT",175),("AULA FT",125)]
with open(f"{D}/ruang.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["ruang","kapasitas"]); w.writerows(caps)
T=[("07.00","07.50"),("07.50","08.40"),("08.40","09.30"),("09.30","10.20"),("10.20","11.10"),("11.10","12.00"),
   ("12.00","12.50"),("12.50","13.40"),("13.40","14.30"),("14.30","15.20"),("15.20","16.10"),("16.10","17.00")]
with open(f"{D}/slot_waktu.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["periode","mulai","selesai","catatan"])
    for i,(a,b) in enumerate(T,1): w.writerow([i,a,b,"Jumat: tidak dipakai (salat Jumat)" if i==7 else ""])
# slot yang dihindari dosen (simulasi, seed tetap): 2 jendela waktu per dosen, format Hari:periodeawal-periodeakhir (1-based)
rnd=random.Random(2026); hari=["Sen","Sel","Rab","Kam","Jum"]
with open(f"{D}/dosen.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["dosen","hindari"])
    for d in sorted({c[3] for c in C}):
        win=[]
        for _ in range(2):
            ln=rnd.choice([2,3,4]); s=rnd.randint(1,12-ln+1); win.append(f"{rnd.choice(hari)}:{s}-{s+ln-1}")
        w.writerow([d,";".join(win)])
print("OK",len(C))
