"""
Simulator Cache Memory: Direct Mapping vs Set Associative Mapping
-----------------------------------------------------------------
Judul project:
Analisis Perbandingan dan Pengembangan Sistem Cache Memory dalam Meningkatkan
Efisiensi Akses Memori Berdasarkan Metode Direct Mapping dan Set Associative Mapping

Model:
- Alamat adalah alamat BYTE. Alamat blok = alamat // ukuran_blok.
- index = alamat_blok mod jumlah_set ; tag = alamat_blok // jumlah_set.
- Direct Mapping  = asosiatif 1-way  (jumlah_set = jumlah_line).
- Set Associative = asosiatif k-way  (k = 2, 4, ...). k = jumlah_line -> fully associative.
- Kebijakan penggantian: LRU (default) atau FIFO.
- Cache awal kosong. Biaya: hit = 1 siklus, miss = 10 siklus (asumsi model relatif,
  bukan pengukuran CPU fisik).
- Klasifikasi miss "3C": compulsory, capacity, conflict.

Hanya memakai library standar Python.  Jalankan:  python cache_simulator.py
"""

import csv
import os
import random
from collections import OrderedDict

HIT_COST = 1      # siklus (asumsi model)
MISS_COST = 10    # siklus (asumsi model)
HERE = os.path.dirname(os.path.abspath(__file__))


class Cache:
    """Cache set-associative k-way (k=1 -> direct mapping)."""

    def __init__(self, size_bytes, block_bytes, ways, policy="LRU"):
        lines = size_bytes // block_bytes
        if lines % ways != 0:
            raise ValueError("jumlah line harus habis dibagi jumlah way")
        self.block = block_bytes
        self.ways = ways
        self.sets_n = lines // ways
        self.policy = policy
        self.sets = [OrderedDict() for _ in range(self.sets_n)]

    def access(self, addr):
        """Mengembalikan (hit, index_set, tag)."""
        block = addr // self.block
        idx = block % self.sets_n
        tag = block // self.sets_n
        s = self.sets[idx]
        if tag in s:
            if self.policy == "LRU":
                s.move_to_end(tag)          # tandai paling baru dipakai
            return True, idx, tag
        if len(s) >= self.ways:
            s.popitem(last=False)           # buang paling lama (LRU/FIFO)
        s[tag] = True
        return False, idx, tag


def simulate(addrs, size_bytes=128, block_bytes=16, ways=1, policy="LRU"):
    """Simulasikan satu konfigurasi dan klasifikasikan miss (3C)."""
    cache = Cache(size_bytes, block_bytes, ways, policy)
    lines = size_bytes // block_bytes
    fa = Cache(size_bytes, block_bytes, lines, "LRU")   # referensi untuk capacity miss
    seen = set()
    hits = comp = cap = conf = 0
    for a in addrs:
        hit, _, _ = cache.access(a)
        fa_hit, _, _ = fa.access(a)
        blk = a // block_bytes
        if hit:
            hits += 1
        elif blk not in seen:
            comp += 1
        elif not fa_hit:
            cap += 1
        else:
            conf += 1
        seen.add(blk)
    n = len(addrs)
    misses = n - hits
    cycles = hits * HIT_COST + misses * MISS_COST
    return {
        "accesses": n, "hits": hits, "misses": misses,
        "hit_rate": hits / n * 100, "miss_rate": misses / n * 100,
        "compulsory": comp, "capacity": cap, "conflict": conf,
        "cycles": cycles, "avg_cycles": cycles / n,
    }


def design_name(ways, lines):
    if ways == 1:
        return "Direct Mapping"
    if ways == lines:
        return "Fully Associative"
    return f"{ways}-Way Set Associative"


# ---------------------------------------------------------------- workload
def wl_sequential():
    """Pindai array 512 B (word 4 B) dua kali -> lokalitas spasial."""
    return [i for _ in range(2) for i in range(0, 512, 4)]


def wl_loop():
    """Loop kecil 64 B diulang 20 kali -> lokalitas temporal."""
    return [i for _ in range(20) for i in range(0, 64, 4)]


def wl_dot():
    """Dot product: sum += a[i]*b[i]; a di 0, b di 128 (selisih = ukuran cache)."""
    out = []
    for _ in range(4):
        for i in range(32):
            out += [0 + 4 * i, 128 + 4 * i]
    return out


def wl_vadd():
    """Vector add: c[i] = a[i] + b[i]; a di 0, b di 128, c di 256 (3 aliran)."""
    out = []
    for _ in range(4):
        for i in range(32):
            out += [0 + 4 * i, 128 + 4 * i, 256 + 4 * i]
    return out


def wl_matrix_col():
    """Matriks int 8x8 (baris 32 B) ditelusuri per kolom, diulang 4 kali."""
    out = []
    for _ in range(4):
        for col in range(8):
            for row in range(8):
                out.append(row * 32 + col * 4)
    return out


def wl_random(seed=42):
    """Akses acak seragam pada daerah 1 KB (tanpa lokalitas)."""
    r = random.Random(seed)
    return [r.randrange(0, 1024, 4) for _ in range(2000)]


def wl_local_random(seed=42):
    """80% akses ke daerah panas 96 B, 20% acak di 1 KB (lokalitas sedang)."""
    r = random.Random(seed)
    out = []
    for _ in range(2000):
        if r.random() < 0.8:
            out.append(r.randrange(0, 96, 4))
        else:
            out.append(r.randrange(0, 1024, 4))
    return out


WORKLOADS = {
    "Sequential": wl_sequential,
    "Loop kecil": wl_loop,
    "Dot product (2 aliran)": wl_dot,
    "Vector add (3 aliran)": wl_vadd,
    "Matriks per kolom": wl_matrix_col,
    "Acak seragam": wl_random,
    "Acak berlokalitas": wl_local_random,
}

CFG_SIZE, CFG_BLOCK = 128, 16          # 8 line
WAYS_LIST = [1, 2, 4, 8]


def run_main():
    rows = []
    lines = CFG_SIZE // CFG_BLOCK
    for wname, fn in WORKLOADS.items():
        addrs = fn()
        for w in WAYS_LIST:
            r = simulate(addrs, CFG_SIZE, CFG_BLOCK, w, "LRU")
            rows.append({"workload": wname, "design": design_name(w, lines),
                         "ways": w, "policy": "LRU", **r})
    return rows


def run_policy():
    rows = []
    for wname, fn in WORKLOADS.items():
        addrs = fn()
        for pol in ("LRU", "FIFO"):
            r = simulate(addrs, CFG_SIZE, CFG_BLOCK, 2, pol)
            rows.append({"workload": wname, "policy": pol, **r})
    return rows


def run_size_sweep():
    rows = []
    for wname in ("Sequential", "Matriks per kolom", "Acak berlokalitas", "Acak seragam"):
        addrs = WORKLOADS[wname]()
        for size in (64, 128, 256, 512, 1024):
            for w in (1, 2, 4):
                r = simulate(addrs, size, CFG_BLOCK, w, "LRU")
                rows.append({"workload": wname, "size_bytes": size, "ways": w, **r})
    return rows


def run_block_sweep():
    rows = []
    for wname in ("Sequential", "Acak berlokalitas", "Acak seragam"):
        addrs = WORKLOADS[wname]()
        for blk in (4, 8, 16, 32, 64):
            for w in (1, 2):
                r = simulate(addrs, CFG_SIZE, blk, w, "LRU")
                rows.append({"workload": wname, "block_bytes": blk, "ways": w, **r})
    return rows


def trace_example(blocks, lines=4, ways=1):
    """Jejak akses kecil (1 alamat = 1 blok) untuk ilustrasi di laporan."""
    c = Cache(lines, 1, ways, "LRU")
    out = []
    for b in blocks:
        hit, idx, tag = c.access(b)
        out.append((b, idx, tag, "HIT" if hit else "MISS"))
    return out


def write_csv(path, rows):
    with open(os.path.join(HERE, path), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})


def main():
    main_rows = run_main()
    write_csv("hasil_pengujian.csv", main_rows)
    write_csv("hasil_kebijakan_lru_fifo.csv", run_policy())
    write_csv("hasil_sweep_ukuran_cache.csv", run_size_sweep())
    write_csv("hasil_sweep_ukuran_blok.csv", run_block_sweep())

    lines = []
    lines.append("SIMULASI CACHE MEMORY - DIRECT MAPPING vs SET ASSOCIATIVE")
    lines.append(f"Cache {CFG_SIZE} B, blok {CFG_BLOCK} B ({CFG_SIZE // CFG_BLOCK} line), "
                 f"LRU | Hit={HIT_COST} siklus, Miss={MISS_COST} siklus")
    lines.append("-" * 96)
    lines.append(f"{'Workload':<24}{'Desain':<24}{'Akses':>6}{'Hit':>6}{'Miss':>6}"
                 f"{'HitRate':>9}{'Comp':>6}{'Cap':>6}{'Conf':>6}{'Siklus/akses':>14}")
    for r in main_rows:
        lines.append(f"{r['workload']:<24}{r['design']:<24}{r['accesses']:>6}{r['hits']:>6}"
                     f"{r['misses']:>6}{r['hit_rate']:>8.2f}%{r['compulsory']:>6}"
                     f"{r['capacity']:>6}{r['conflict']:>6}{r['avg_cycles']:>14.2f}")
    lines.append("")
    lines.append("CONTOH JEJAK (cache 4 line, 1 alamat = 1 blok, akses 0 4 0 4 0 4 1 5 1 5)")
    seq = [0, 4, 0, 4, 0, 4, 1, 5, 1, 5]
    for ways, nm in ((1, "Direct Mapping"), (2, "2-Way Set Associative")):
        lines.append(f"  {nm}:")
        for b, idx, tag, st in trace_example(seq, 4, ways):
            lines.append(f"    alamat {b}: index={idx} tag={tag} -> {st}")
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(HERE, "hasil_simulasi.txt"), "w", encoding="utf-8") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
