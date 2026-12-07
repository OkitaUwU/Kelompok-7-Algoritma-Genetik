"""Pemuatan data dan pembentukan struktur masalah (Problem)."""
import csv, os
import numpy as np
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
HARI3 = {"Sen": 0, "Sel": 1, "Rab": 2, "Kam": 3, "Jum": 4}
NP = 12                      # periode per hari (50 menit, 07.00-17.00)
NSLOT = 5 * NP               # 60 slot (hari x periode)
BLOCKED = (4 * NP + 6,)      # Jumat 12.00-12.50 tidak dipakai
W_HARD = 1000                # bobot kendala keras
W_SOFT = dict(S1=3, S2=2, S3=2, S4=2, S5=2, S6=1)
MAX_LEC, MAX_GRP = 6, 6      # batas beban harian (periode)

def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

class Problem:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        m = _read(os.path.join(data_dir, "matkul.csv"))
        self.rooms = _read(os.path.join(data_dir, "ruang.csv"))
        self.periods = _read(os.path.join(data_dir, "slot_waktu.csv"))
        dos = _read(os.path.join(data_dir, "dosen.csv"))
        self.courses = m
        self.n = len(m)
        self.nr = len(self.rooms)
        self.cap = np.array([int(r["kapasitas"]) for r in self.rooms])
        self.L = np.array([int(c["sks"]) for c in m])
        self.stu = np.array([int(c["peserta"]) for c in m])
        self.lec_names = sorted({c["dosen"] for c in m})
        self.lec = np.array([self.lec_names.index(c["dosen"]) for c in m])
        self.grp_names = sorted({g for c in m for g in c["kelompok"].split("|")})
        self.grp_of = [[self.grp_names.index(g) for g in c["kelompok"].split("|")] for c in m]
        av = np.zeros((len(self.lec_names), NSLOT), dtype=np.int32)
        for r in dos:
            li = self.lec_names.index(r["dosen"])
            for w in r["hindari"].split(";"):
                h, rng_ = w.split(":"); a, b = map(int, rng_.split("-"))
                for p in range(a, b + 1): av[li, HARI3[h] * NP + p - 1] = 1
        self.avoid = av
        self.cum = np.concatenate([np.zeros((av.shape[0], 1), np.int32), np.cumsum(av, 1)], 1)
        ij = [(i, j) for i in range(self.n) for j in range(i + 1, self.n)]
        self.PI = np.array([a for a, _ in ij]); self.PJ = np.array([b for _, b in ij])
        lp = [(i, j) for i, j in ij if self.lec[i] == self.lec[j]]
        gp = [(i, j) for i, j in ij if set(self.grp_of[i]) & set(self.grp_of[j])]
        self.LI = np.array([a for a, _ in lp]); self.LJ = np.array([b for _, b in lp])
        self.GI = np.array([a for a, _ in gp]); self.GJ = np.array([b for _, b in gp])
        self.lidx, self.lmask = self._pad([[i for i in range(self.n) if self.lec[i] == k] for k in range(len(self.lec_names))])
        self.gidx, self.gmask = self._pad([[i for i in range(self.n) if g in self.grp_of[i]] for g in range(len(self.grp_names))])
        ent = [[self.lec[i] == k for i in range(self.n)] for k in range(len(self.lec_names))]
        ent += [[g in self.grp_of[i] for i in range(self.n)] for g in range(len(self.grp_names))]
        self.ent = np.array(ent, dtype=bool)
        self.gmin = np.array([-(-int(sum(self.L[i] for i in range(self.n) if g in self.grp_of[i])) // MAX_GRP) for g in range(len(self.grp_names))])
        self.lmin = np.array([-(-int(sum(self.L[i] for i in range(self.n) if self.lec[i] == k)) // MAX_LEC) for k in range(len(self.lec_names))])
        self.valid_starts = {l: [s for s in range(NSLOT) if self.start_ok(s, l)] for l in set(self.L.tolist())}
        self.rooms_ok = [np.nonzero(self.cap >= s)[0].tolist() for s in self.stu]

    @staticmethod
    def _pad(lists):
        k = max(len(x) for x in lists)
        idx = np.zeros((len(lists), k), dtype=int); mask = np.zeros((len(lists), k), dtype=bool)
        for r, x in enumerate(lists):
            idx[r, :len(x)] = x; mask[r, :len(x)] = True
        return idx, mask

    @staticmethod
    def start_ok(s, l):
        return (s % NP) + l <= NP and not any(s <= b < s + l for b in BLOCKED)

    def label(self, slot, l):
        d, p = divmod(int(slot), NP)
        return HARI[d], self.periods[p]["mulai"], self.periods[min(p + l - 1, NP - 1)]["selesai"]
