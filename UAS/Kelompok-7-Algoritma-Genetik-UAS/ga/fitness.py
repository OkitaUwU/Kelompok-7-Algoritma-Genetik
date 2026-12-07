"""Fungsi fitness (vektor, seluruh populasi sekaligus).
H1 dosen bentrok, H2 ruang bentrok, H3 kelompok mahasiswa bentrok, H4 kapasitas ruang,
H5 blok waktu tidak sah (melewati hari / jam Jumat). S1 preferensi dosen, S2 jeda kosong mahasiswa,
S3 beban harian dosen > 6 periode, S4 beban harian kelompok > 6 periode, S5 hari kuliah berlebih
(dosen dan kelompok melebihi jumlah hari minimum), S6 pemborosan kapasitas ruang (kapasitas > 2x peserta).
penalti = W_HARD*H + sum(w_k*S_k);  fitness = 1/(1+penalti)."""
import numpy as np
from .data import NP, NSLOT, BLOCKED, W_HARD, W_SOFT, MAX_LEC, MAX_GRP

def _daily(slot, L, idx, mask, limit):
    """Untuk tiap entitas (dosen/kelompok) dan hari: jeda kosong dan kelebihan beban."""
    s = slot[:, idx]; l = L[idx][None]
    day = s // NP; per = s % NP
    idle = 0; excess = 0; act = 0
    for d in range(5):
        m = (day == d) & mask[None]
        tot = (l * m).sum(-1)
        mn = np.where(m, per, 99).min(-1); mx = np.where(m, per + l, -1).max(-1)
        idle = idle + np.where(tot > 0, np.clip(mx - mn - tot, 0, None), 0).sum(-1)
        excess = excess + np.clip(tot - limit, 0, None).sum(-1)
        act = act + (tot > 0)
    return idle, excess, act

def evaluate(pb, slot, room):
    """slot, room: array (P, n). Mengembalikan dict array (P,)."""
    L = pb.L
    end = slot + L[None]
    def ov(I, J): return (slot[:, I] < end[:, J]) & (slot[:, J] < end[:, I])
    H1 = ov(pb.LI, pb.LJ).sum(1)
    H3 = ov(pb.GI, pb.GJ).sum(1)
    H2 = (ov(pb.PI, pb.PJ) & (room[:, pb.PI] == room[:, pb.PJ])).sum(1)
    H4 = (pb.stu[None] > pb.cap[room]).sum(1)
    bad = ((slot % NP) + L[None] > NP)
    for b in BLOCKED: bad |= (slot <= b) & (b < end)
    H5 = bad.sum(1)
    e = np.minimum(end, NSLOT)
    S1 = (pb.cum[pb.lec[None], e] - pb.cum[pb.lec[None], slot]).sum(1)
    S2, S4, ga_ = _daily(slot, L, pb.gidx, pb.gmask, MAX_GRP)
    _, S3, la_ = _daily(slot, L, pb.lidx, pb.lmask, MAX_LEC)
    S5 = np.clip(ga_ - pb.gmin[None], 0, None).sum(1) + np.clip(la_ - pb.lmin[None], 0, None).sum(1)
    S6 = (pb.cap[room] > 2 * pb.stu[None]).sum(1)
    H = H1 + H2 + H3 + H4 + H5
    S = W_SOFT["S1"] * S1 + W_SOFT["S2"] * S2 + W_SOFT["S3"] * S3 + W_SOFT["S4"] * S4 + W_SOFT["S5"] * S5 + W_SOFT["S6"] * S6
    pen = W_HARD * H + S
    return dict(H1=H1, H2=H2, H3=H3, H4=H4, H5=H5, S1=S1, S2=S2, S3=S3, S4=S4, S5=S5, S6=S6, H=H, S=S, pen=pen, fit=1.0 / (1.0 + pen))
