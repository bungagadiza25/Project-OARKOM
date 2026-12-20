"""Membuat semua diagram project (PNG) ke folder diagram/.  Butuh: matplotlib."""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "diagram")
os.makedirs(OUT, exist_ok=True)

C = {"blue": "#2563A8", "lblue": "#DCE9F7", "green": "#2E8B57", "lgreen": "#DDF1E4",
     "red": "#C0392B", "lred": "#F8DCD8", "orange": "#E08A1E", "lorange": "#FBE8CC",
     "gray": "#555555", "lgray": "#EEEEEE", "dark": "#1F2933"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def box(ax, x, y, w, h, text, fc, ec, fs=10, bold=False, tc=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=tc or C["dark"])


def arrow(ax, x1, y1, x2, y2, text=None, color=None, rad=0.0, tx=0, ty=0.12, fs=9):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color or C["dark"], lw=1.6,
                                connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((x1 + x2) / 2 + tx, (y1 + y2) / 2 + ty, text, ha="center", fontsize=fs,
                color=color or C["dark"], fontweight="bold")


def canvas(w, h, xl, yl):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, xl); ax.set_ylim(0, yl); ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# 1. Arsitektur sistem memori ------------------------------------------------
def d_arsitektur():
    fig, ax = canvas(11, 4.2, 11, 4.2)
    box(ax, 0.3, 1.5, 1.8, 1.3, "CPU\n(Prosesor)", C["lblue"], C["blue"], 12, True)
    box(ax, 4.0, 1.5, 2.4, 1.3, "Cache Memory\n(kecil, cepat)", C["lgreen"], C["green"], 12, True)
    box(ax, 8.2, 1.5, 2.5, 1.3, "Memori Utama\n(besar, lambat)", C["lorange"], C["orange"], 12, True)
    arrow(ax, 2.1, 2.45, 4.0, 2.45, "Alamat", C["blue"], ty=0.15)
    arrow(ax, 4.0, 1.85, 2.1, 1.85, "Data (HIT)", C["green"], ty=-0.35)
    arrow(ax, 6.4, 2.45, 8.2, 2.45, "Alamat blok (MISS)", C["red"], ty=0.15)
    arrow(ax, 8.2, 1.85, 6.4, 1.85, "Blok data", C["orange"], ty=-0.35)
    ax.text(5.5, 3.75, "Sistem Hierarki Memori: CPU - Cache - Memori Utama", ha="center",
            fontsize=13, fontweight="bold")
    ax.text(5.5, 0.55, "HIT: blok ditemukan di cache (1 siklus)   |   MISS: blok diambil dari memori utama "
            "lalu disalin ke cache (10 siklus)", ha="center", fontsize=9.5, color=C["gray"])
    save(fig, "01_arsitektur_sistem_memori.png")


# 2. Pembagian alamat --------------------------------------------------------
def d_alamat():
    fig, axs = plt.subplots(2, 1, figsize=(11, 5.4))
    specs = [("Direct Mapping (8 line)", 9, 3, 4, "Index = 3 bit (memilih 1 dari 8 line)"),
             ("2-Way Set Associative (4 set x 2 way)", 10, 2, 4, "Index = 2 bit (memilih 1 dari 4 set)")]
    for ax, (ttl, tb, ib, ob, note) in zip(axs, specs):
        ax.set_xlim(0, 16); ax.set_ylim(0, 3); ax.axis("off")
        total = tb + ib + ob
        x = 0.4
        for lab, n, fc, ec in (("Tag", tb, C["lorange"], C["orange"]),
                               ("Index", ib, C["lgreen"], C["green"]),
                               ("Offset", ob, C["lblue"], C["blue"])):
            w = 15.2 * n / total
            ax.add_patch(Rectangle((x, 0.9), w, 1.0, fc=fc, ec=ec, lw=1.8))
            ax.text(x + w / 2, 1.4, f"{lab}\n{n} bit", ha="center", va="center",
                    fontsize=10.5, fontweight="bold")
            x += w
        ax.text(0.4, 2.35, ttl + f"  -  alamat {total} bit, blok 16 B", fontsize=11.5, fontweight="bold")
        ax.text(0.4, 0.45, note + "; Offset 4 bit = posisi byte dalam blok 16 B; Tag dibandingkan untuk "
                "menentukan hit/miss", fontsize=9, color=C["gray"])
    fig.suptitle("Pembagian Bit Alamat 16 bit (cache 128 B, blok 16 B)", fontsize=13, fontweight="bold", y=1.0)
    save(fig, "02_pembagian_alamat.png")


# 3. Direct mapping ----------------------------------------------------------
def d_direct():
    fig, ax = canvas(11, 6.2, 11, 6.2)
    ax.text(5.5, 5.9, "Struktur Direct Mapping (setiap blok hanya punya 1 line tujuan)", ha="center",
            fontsize=13, fontweight="bold")
    ax.text(1.4, 5.4, "Memori Utama (blok)", ha="center", fontweight="bold", fontsize=10)
    ax.text(8.1, 5.4, "Cache (8 line)", ha="center", fontweight="bold", fontsize=10)
    blocks = [0, 1, 2, 3, 8, 9, 16, 17]
    cols = {0: C["blue"], 1: C["green"], 2: C["orange"], 3: C["red"]}
    # lines di kanan
    for i in range(8):
        y = 4.7 - i * 0.55
        ax.add_patch(Rectangle((6.6, y), 3.0, 0.45, fc="white", ec=C["gray"], lw=1.3))
        ax.text(6.75, y + 0.22, f"Line {i}", ha="left", va="center", fontsize=9, fontweight="bold")
        ax.text(7.85, y + 0.22, "V | Tag", ha="center", va="center", fontsize=8, color=C["gray"])
        ax.text(9.0, y + 0.22, "Data 16 B", ha="center", va="center", fontsize=8, color=C["gray"])
    # blok di kiri
    for k, b in enumerate(blocks):
        y = 4.7 - k * 0.55
        c = cols[b % 4] if b % 8 < 4 else cols[b % 4]
        idx = b % 8
        ax.add_patch(Rectangle((0.4, y), 2.0, 0.45, fc=C["lgray"], ec=c, lw=2))
        ax.text(1.4, y + 0.22, f"Blok {b}", ha="center", va="center", fontsize=9)
        ty = 4.7 - idx * 0.55 + 0.22
        ax.annotate("", xy=(6.6, ty), xytext=(2.4, y + 0.22),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2, alpha=0.8))
    ax.text(5.0, 0.62, "Rumus: line = (alamat blok) mod 8.\nBlok 0, 8, 16 --> Line 0 (saling menggusur / konflik);"
            " Blok 1, 9, 17 --> Line 1", ha="center", va="top", fontsize=9.5, color=C["dark"])
    ax.text(5.0, -0.1, "Keuntungan: hardware sederhana, 1 komparator.   Kelemahan: rawan conflict miss.",
            ha="center", fontsize=9.5, color=C["gray"])
    save(fig, "03_struktur_direct_mapping.png")


# 4. Set associative ---------------------------------------------------------
def d_setassoc():
    fig, ax = canvas(11, 6.2, 11, 6.2)
    ax.text(5.5, 5.9, "Struktur 2-Way Set Associative (4 set x 2 way)", ha="center", fontsize=13,
            fontweight="bold")
    ax.text(1.4, 5.4, "Memori Utama (blok)", ha="center", fontweight="bold", fontsize=10)
    ax.text(7.65, 5.62, "Cache: Way 0  |  Way 1", ha="center", fontweight="bold", fontsize=10)
    blocks = [0, 1, 2, 3, 4, 5, 8, 12]
    cols = {0: C["blue"], 1: C["green"], 2: C["orange"], 3: C["red"]}
    for s in range(4):
        y = 4.55 - s * 1.0
        ax.add_patch(Rectangle((5.4, y - 0.05), 4.5, 0.95, fc=cols[s] + "18", ec=cols[s], lw=1.6, ls="--"))
        ax.text(10.05, y + 0.42, f"Set {s}", ha="left", va="center", fontsize=9.5, fontweight="bold")
        for w in range(2):
            ax.add_patch(Rectangle((5.55 + w * 2.15, y + 0.05), 2.0, 0.75, fc="white", ec=C["gray"], lw=1.2))
            ax.text(6.55 + w * 2.15, y + 0.42, "V|Tag|Data", ha="center", va="center", fontsize=8,
                    color=C["gray"])
    for k, b in enumerate(blocks):
        y = 4.7 - k * 0.55
        s = b % 4
        c = cols[s]
        ax.add_patch(Rectangle((0.4, y), 2.0, 0.45, fc=C["lgray"], ec=c, lw=2))
        ax.text(1.4, y + 0.22, f"Blok {b}", ha="center", va="center", fontsize=9)
        ty = 4.55 - s * 1.0 + 0.42
        ax.annotate("", xy=(5.4, ty), xytext=(2.4, y + 0.22),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2, alpha=0.8))
    ax.text(5.5, 0.5, "Rumus: set = (alamat blok) mod 4; blok boleh menempati way mana pun dalam set.\n"
            "Blok 0, 4, 8, 12 --> Set 0: dua di antaranya dapat berada bersamaan (kebijakan LRU).",
            ha="center", va="top", fontsize=9.5)
    ax.text(5.5, -0.2, "Keuntungan: konflik berkurang.   Kelemahan: 2 komparator + logika LRU (hardware lebih rumit).",
            ha="center", fontsize=9.5, color=C["gray"])
    save(fig, "04_struktur_set_associative.png")


# 5. Flowchart ---------------------------------------------------------------
def d_flow():
    fig, ax = canvas(9.6, 12.4, 9.6, 12.4)
    X = 4.2

    def term(y, t, w=4.6):
        box(ax, X - w / 2, y - 0.4, w, 0.8, t, C["lgray"], C["gray"], 10, True)

    def proc(x, y, t, w, fc=None, ec=None, h=0.8):
        box(ax, x - w / 2, y - h / 2, w, h, t, fc or C["lblue"], ec or C["blue"], 9.5)

    def dec(y, t):
        ax.add_patch(Polygon([[X, y + 0.65], [X + 1.6, y], [X, y - 0.65], [X - 1.6, y]],
                             fc=C["lorange"], ec=C["orange"], lw=1.6))
        ax.text(X, y, t, ha="center", va="center", fontsize=9.5, fontweight="bold")

    def path(pts, color=None, head=True):
        color = color or C["dark"]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs[:-1] + [xs[-1]] if not head else xs[:-1], ys[:-1] + [ys[-1]] if not head else ys[:-1],
                color=color, lw=1.6, solid_capstyle="butt")
        if head:
            ax.annotate("", xy=pts[-1], xytext=pts[-2],
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=0, shrinkB=0))

    def lab(x, y, t, color):
        ax.text(x, y, t, fontsize=9, fontweight="bold", color=color, ha="center", va="center")

    ax.text(4.8, 12.1, "Diagram Alir Algoritma Simulasi Cache", ha="center", fontsize=13, fontweight="bold")
    ax.text(4.8, 11.75, "(Direct Mapping = kasus khusus 1 way)", ha="center", fontsize=9.5, color=C["gray"])

    term(11.0, "Mulai: ambil alamat berikutnya")
    path([(X, 10.6), (X, 10.3)])
    proc(X, 9.9, "blok = alamat // ukuran blok\nindex = blok mod jumlah set\ntag = blok // jumlah set", 4.8, h=0.8)
    path([(X, 9.5), (X, 9.05)])
    dec(8.4, "Tag ada di\nset[index]?")
    # HIT
    path([(X + 1.6, 8.4), (6.4, 8.4)], C["green"]); lab(6.1, 8.62, "YA", C["green"])
    proc(7.65, 8.4, "HIT: hits += 1\nsiklus += 1\n(LRU: tandai terbaru)", 2.5, C["lgreen"], C["green"], h=0.95)
    # MISS jalur
    path([(X, 7.75), (X, 7.05)], C["red"]); lab(X + 0.55, 7.4, "TIDAK", C["red"])
    dec(6.4, "Set sudah\npenuh?")
    path([(X, 5.75), (X, 5.3)], C["red"]); lab(X + 0.4, 5.52, "YA", C["red"])
    proc(X, 4.9, "Buang blok korban\n(LRU: paling lama tak dipakai;\nDM: isi line tersebut)", 4.4, C["lred"], C["red"], h=0.8)
    path([(X, 4.5), (X, 3.9)], C["red"])
    path([(X + 1.6, 6.4), (6.7, 6.4), (6.7, 3.5), (X + 2.2, 3.5)], C["green"]); lab(6.25, 6.62, "TIDAK", C["green"])
    proc(X, 3.5, "MISS: misses += 1, siklus += 10\nsimpan tag ke set[index]", 4.4, C["lred"], C["red"], h=0.8)
    path([(X, 3.1), (X, 2.55)])
    dec(1.9, "Masih ada\nalamat?")
    # HIT -> loop decision
    path([(7.65, 7.925), (7.65, 1.9), (X + 1.6, 1.9)], C["green"])
    # loop back
    path([(X - 1.6, 1.9), (0.5, 1.9), (0.5, 11.0), (X - 2.3, 11.0)], C["blue"]); lab(1.3, 2.15, "YA", C["blue"])
    path([(X, 1.25), (X, 0.9)], C["red"]); lab(X + 0.55, 1.07, "TIDAK", C["red"])
    term(0.5, "Selesai: hitung hit rate & siklus")
    save(fig, "05_flowchart_simulasi.png")


# 6-10. Grafik hasil ---------------------------------------------------------
def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def g_hitrate():
    rows = load("hasil_pengujian.csv")
    wls = list(dict.fromkeys(r["workload"] for r in rows))
    designs = list(dict.fromkeys(r["design"] for r in rows))
    colors = [C["red"], C["orange"], C["green"], C["blue"]]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    w = 0.2
    for k, d in enumerate(designs):
        vals = [float(next(r["hit_rate"] for r in rows if r["workload"] == wl and r["design"] == d)) for wl in wls]
        bars = ax.bar([i + (k - 1.5) * w for i in range(len(wls))], vals, w, label=d, color=colors[k])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, f"{v:.0f}", ha="center", fontsize=7.5)
    ax.set_xticks(range(len(wls))); ax.set_xticklabels([x.replace(" (", "\n(") for x in wls], fontsize=9)
    ax.set_ylabel("Hit rate (%)"); ax.set_ylim(0, 112)
    ax.set_title("Perbandingan Hit Rate per Workload dan Tingkat Asosiatif (cache 128 B, blok 16 B)",
                 fontweight="bold")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.17), frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "06_grafik_hit_rate.png")


def g_3c():
    rows = [r for r in load("hasil_pengujian.csv") if r["ways"] in ("1", "2")]
    wls = list(dict.fromkeys(r["workload"] for r in rows))
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.0), sharey=True)
    for ax, ways, ttl in zip(axs, ("1", "2"), ("Direct Mapping", "2-Way Set Associative")):
        sel = {r["workload"]: r for r in rows if r["ways"] == ways}
        comp = [int(sel[w]["compulsory"]) / int(sel[w]["accesses"]) * 100 for w in wls]
        cap = [int(sel[w]["capacity"]) / int(sel[w]["accesses"]) * 100 for w in wls]
        conf = [int(sel[w]["conflict"]) / int(sel[w]["accesses"]) * 100 for w in wls]
        x = range(len(wls))
        ax.bar(x, comp, color=C["blue"], label="Compulsory")
        ax.bar(x, cap, bottom=comp, color=C["orange"], label="Capacity")
        ax.bar(x, conf, bottom=[a + b for a, b in zip(comp, cap)], color=C["red"], label="Conflict")
        short = {"Sequential": "Seq.", "Loop kecil": "Loop", "Dot product (2 aliran)": "Dot\nprod.",
                 "Vector add (3 aliran)": "Vec.\nadd", "Matriks per kolom": "Matriks\nkolom",
                 "Acak seragam": "Acak\nseragam", "Acak berlokalitas": "Acak\nlokal"}
        ax.set_xticks(list(x)); ax.set_xticklabels([short[w] for w in wls], fontsize=9)
        ax.set_title(ttl, fontweight="bold"); ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("Miss rate (% dari seluruh akses)")
    axs[0].legend(frameon=False)
    fig.suptitle("Komposisi Miss (3C): Compulsory, Capacity, Conflict", fontweight="bold", fontsize=13)
    save(fig, "07_komposisi_miss_3c.png")


def g_cycles():
    rows = load("hasil_pengujian.csv")
    wls = list(dict.fromkeys(r["workload"] for r in rows))
    fig, ax = plt.subplots(figsize=(12, 4.8))
    colors = {"1": C["red"], "2": C["orange"], "4": C["green"], "8": C["blue"]}
    names = {"1": "Direct Mapping", "2": "2-Way SA", "4": "4-Way SA", "8": "Fully Assoc."}
    w = 0.2
    for k, ways in enumerate(("1", "2", "4", "8")):
        vals = [float(next(r["avg_cycles"] for r in rows if r["workload"] == wl and r["ways"] == ways)) for wl in wls]
        ax.bar([i + (k - 1.5) * w for i in range(len(wls))], vals, w, color=colors[ways], label=names[ways])
    ax.set_xticks(range(len(wls))); ax.set_xticklabels([x.replace(" (", "\n(") for x in wls], fontsize=9)
    ax.set_ylabel("Rata-rata siklus per akses (model)")
    ax.set_title("Estimasi Waktu Akses Rata-rata (hit = 1 siklus, miss = 10 siklus)", fontweight="bold")
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17))
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "08_grafik_siklus_per_akses.png")


def g_size():
    rows = load("hasil_sweep_ukuran_cache.csv")
    wls = ["Acak berlokalitas", "Matriks per kolom", "Acak seragam", "Sequential"]
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.2))
    names = {"1": "Direct", "2": "2-Way", "4": "4-Way"}
    col = {"1": C["red"], "2": C["orange"], "4": C["green"]}
    mk = {"1": "o", "2": "s", "4": "^"}
    for ax, wl in zip(axs.flat, wls):
        for ways in ("1", "2", "4"):
            sel = [r for r in rows if r["workload"] == wl and r["ways"] == ways]
            ax.plot([int(r["size_bytes"]) for r in sel], [float(r["hit_rate"]) for r in sel],
                    marker=mk[ways], color=col[ways], label=names[ways], lw=1.8,
                    ls={"1": "-", "2": "--", "4": ":"}[ways])
        ax.set_xscale("log", base=2); ax.set_xticks([64, 128, 256, 512, 1024])
        ax.set_xticklabels(["64", "128", "256", "512", "1K"])
        ax.set_title(wl, fontsize=10.5, fontweight="bold"); ax.set_ylim(-3, 103)
        ax.set_xlabel("Ukuran cache (byte)"); ax.set_ylabel("Hit rate (%)")
        ax.spines[["top", "right"]].set_visible(False)
    axs[0][0].legend(frameon=False)
    fig.suptitle("Pengaruh Ukuran Cache terhadap Hit Rate (blok 16 B)", fontweight="bold", fontsize=13)
    fig.tight_layout()
    save(fig, "09_pengaruh_ukuran_cache.png")


def g_block():
    rows = load("hasil_sweep_ukuran_blok.csv")
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    for wl, c in (("Sequential", C["blue"]), ("Acak berlokalitas", C["green"]), ("Acak seragam", C["orange"])):
        sel = [r for r in rows if r["workload"] == wl and r["ways"] == "2"]
        ax.plot([int(r["block_bytes"]) for r in sel], [float(r["hit_rate"]) for r in sel], marker="o",
                color=c, label=wl, lw=1.8)
    ax.set_xscale("log", base=2); ax.set_xticks([4, 8, 16, 32, 64]); ax.set_xticklabels(["4", "8", "16", "32", "64"])
    ax.set_xlabel("Ukuran blok (byte)"); ax.set_ylabel("Hit rate (%)")
    ax.set_title("Pengaruh Ukuran Blok (2-way, cache 128 B)", fontweight="bold")
    ax.legend(frameon=False); ax.spines[["top", "right"]].set_visible(False)
    save(fig, "10_pengaruh_ukuran_blok.png")


# 11. Jejak akses ------------------------------------------------------------
def d_trace():
    import cache_simulator as cs
    seq = [0, 4, 0, 4, 0, 4, 1, 5, 1, 5]
    fig, axs = plt.subplots(2, 1, figsize=(11, 5.6))
    for ax, ways, ttl in zip(axs, (1, 2), ("Direct Mapping (4 line)", "2-Way Set Associative (2 set x 2 way)")):
        tr = cs.trace_example(seq, 4, ways)
        ax.set_xlim(0, len(seq)); ax.set_ylim(0, 2.2); ax.axis("off")
        ax.text(0, 2.05, ttl, fontsize=11.5, fontweight="bold")
        for i, (b, idx, tag, st) in enumerate(tr):
            ok = st == "HIT"
            ax.add_patch(Rectangle((i + 0.05, 0.4), 0.9, 1.3, fc=C["lgreen"] if ok else C["lred"],
                                   ec=C["green"] if ok else C["red"], lw=1.6))
            ax.text(i + 0.5, 1.45, f"Alamat {b}", ha="center", fontsize=8.5, fontweight="bold")
            ax.text(i + 0.5, 1.1, f"idx {idx}", ha="center", fontsize=8)
            ax.text(i + 0.5, 0.8, f"tag {tag}", ha="center", fontsize=8)
            ax.text(i + 0.5, 0.52, st, ha="center", fontsize=9, fontweight="bold",
                    color=C["green"] if ok else C["red"])
    fig.suptitle("Contoh Jejak Akses: 0 4 0 4 0 4 1 5 1 5 (blok 0 dan 4 berebut index yang sama)",
                 fontweight="bold", fontsize=12)
    fig.tight_layout()
    save(fig, "11_contoh_jejak_akses.png")


if __name__ == "__main__":
    d_arsitektur(); d_alamat(); d_direct(); d_setassoc(); d_flow(); d_trace()
    g_hitrate(); g_3c(); g_cycles(); g_size(); g_block()
    print(sorted(os.listdir(OUT)))
