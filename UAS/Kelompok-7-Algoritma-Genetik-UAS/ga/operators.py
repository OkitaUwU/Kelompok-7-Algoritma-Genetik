"""Operator genetika (ditulis sendiri; NumPy hanya untuk vektorisasi)."""
import numpy as np
from .data import NSLOT

def init_pop(pb, P, rng):
    return rng.integers(0, NSLOT, (P, pb.n)), rng.integers(0, pb.nr, (P, pb.n))

def select_tournament(fit, rng, m, k=3):
    idx = rng.integers(0, len(fit), (m, k))
    return idx[np.arange(m), np.argmax(fit[idx], 1)]

def select_roulette(fit, rng, m):
    return rng.choice(len(fit), size=m, p=fit / fit.sum())

def mask_one_point(pb, n, rng):
    return np.arange(pb.n)[None] < rng.integers(1, pb.n, (n, 1))

def mask_uniform(pb, n, rng):
    return rng.random((n, pb.n)) < 0.5

def mask_domain(pb, n, rng):
    """Crossover khusus domain: seluruh sesi milik satu dosen atau satu kelompok mahasiswa ditukar sekaligus."""
    return ~pb.ent[rng.integers(0, len(pb.ent), n)]

MASKS = dict(one_point=mask_one_point, uniform=mask_uniform, domain=mask_domain)

def crossover(pb, kind, ps, pr, qs, qr, rng):
    m = MASKS[kind](pb, len(ps), rng)
    return (np.where(m, ps, qs), np.where(m, pr, qr)), (np.where(m, qs, ps), np.where(m, qr, pr))

def mutate(pb, slot, room, pm, rng):
    mk = rng.random(slot.shape) < pm
    return (np.where(mk, rng.integers(0, NSLOT, slot.shape), slot),
            np.where(mk, rng.integers(0, pb.nr, room.shape), room))

def _ok(pb, i, s, r):
    return pb.cap[r] >= pb.stu[i] and 0 <= s < NSLOT and pb.start_ok(s, int(pb.L[i]))

def repair(pb, slot, room, rng, tries=40):
    """Operator repair: sesi yang bentrok / melanggar kapasitas / blok tidak sah dipindahkan ke
    (slot, ruang) bebas bentrok; sesi yang sudah sah tidak diubah."""
    slot = slot.copy(); room = room.copy()
    occ_l, occ_r, occ_g = set(), set(), set(); pending = []
    def free(i, s, r):
        for t in range(s, s + pb.L[i]):
            if (pb.lec[i], t) in occ_l or (r, t) in occ_r: return False
            for g in pb.grp_of[i]:
                if (g, t) in occ_g: return False
        return True
    def put(i, s, r):
        for t in range(s, s + pb.L[i]):
            occ_l.add((pb.lec[i], t)); occ_r.add((r, t))
            for g in pb.grp_of[i]: occ_g.add((g, t))
    for i in rng.permutation(pb.n):
        s, r = int(slot[i]), int(room[i])
        if _ok(pb, i, s, r) and free(i, s, r): put(i, s, r)
        else: pending.append(i)
    for i in pending:
        vs = pb.valid_starts[int(pb.L[i])]; rs = pb.rooms_ok[i]; best = None; bc = 1e9; found = 0
        for _ in range(tries):
            s = vs[rng.integers(len(vs))]; r = rs[rng.integers(len(rs))]
            if free(i, s, r):
                c = pb.cum[pb.lec[i], min(s + pb.L[i], NSLOT)] - pb.cum[pb.lec[i], s]
                if c < bc: best, bc = (s, r), c
                found += 1
                if found >= 4: break
        if best is None: best = (vs[rng.integers(len(vs))], rs[rng.integers(len(rs))])
        slot[i], room[i] = best; put(i, *best)
    return slot, room
