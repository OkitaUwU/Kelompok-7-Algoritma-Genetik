"""Penyajian jadwal: daftar sesi, tabel hari x periode, ekspor CSV/Excel."""
import pandas as pd
from .data import HARI, NP

def schedule_df(pb, slot, room):
    rows = []
    for i, c in enumerate(pb.courses):
        h, a, b = pb.label(slot[i], pb.L[i])
        rows.append(dict(No=i + 1, Kode=c["kode"], MataKuliah=c["nama"], Singkatan=c["singkatan"], Kelas=c["kelas"], Semester=c["semester"],
                         Dosen=c["dosen"], SKS=int(pb.L[i]), Peserta=int(pb.stu[i]), Hari=h, Mulai=a, Selesai=b,
                         Ruang=pb.rooms[int(room[i])]["ruang"], Slot=int(slot[i])))
    df = pd.DataFrame(rows)
    df["_h"] = df.Slot // NP; return df.sort_values(["_h", "Slot", "Ruang"]).drop(columns="_h").reset_index(drop=True)

def grid_df(pb, slot, room):
    g = {h: [""] * NP for h in HARI}
    for i, c in enumerate(pb.courses):
        d, p = divmod(int(slot[i]), NP)
        for t in range(p, min(p + int(pb.L[i]), NP)):
            tx = f'{c["singkatan"]} {c["semester"]}-{c["kelas"]} ({pb.rooms[int(room[i])]["ruang"]})'
            g[HARI[d]][t] = (g[HARI[d]][t] + " | " + tx) if g[HARI[d]][t] else tx
    idx = [f'{p["periode"]}. {p["mulai"]}-{p["selesai"]}' for p in pb.periods]
    return pd.DataFrame(g, index=idx)

def export(pb, slot, room, outdir, name="jadwal_terbaik"):
    df = schedule_df(pb, slot, room); gr = grid_df(pb, slot, room)
    df.to_csv(f"{outdir}/{name}.csv", index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(f"{outdir}/{name}.xlsx") as w:
        df.to_excel(w, sheet_name="Daftar Sesi", index=False); gr.to_excel(w, sheet_name="Hari x Periode")
        for g in pb.grp_names:
            sub = df[[g in pb.courses[int(n) - 1]["kelompok"].split("|") for n in df.No]]
            sub[["Hari", "Mulai", "Selesai", "Singkatan", "Dosen", "Ruang"]].to_excel(w, sheet_name=f"Kelompok {g}", index=False)
    return df, gr
