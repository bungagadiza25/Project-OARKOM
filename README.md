# Project Cache Memory

**Analisis Perbandingan dan Pengembangan Sistem Cache Memory dalam Meningkatkan Efisiensi Akses Memori Berdasarkan Metode Direct Mapping dan Set Associative Mapping**

## Isi folder
| Berkas | Keterangan |
|---|---|
| `cache_simulator.py` | Simulator: Direct Mapping, k-way Set Associative, Fully Associative; LRU/FIFO; klasifikasi miss 3C |
| `generate_diagrams.py` | Pembuat 11 diagram (membutuhkan `matplotlib`) |
| `diagram/` | 11 diagram PNG (arsitektur, pembagian alamat, struktur DM dan SA, flowchart, jejak akses, grafik hasil) |
| `hasil_pengujian.csv` | Hasil utama: 7 workload x 4 desain (1, 2, 4, 8 way) |
| `hasil_kebijakan_lru_fifo.csv` | Perbandingan LRU dan FIFO pada 2-way |
| `hasil_sweep_ukuran_cache.csv` | Variasi ukuran cache 64 B - 1 KB |
| `hasil_sweep_ukuran_blok.csv` | Variasi ukuran blok 4 - 64 B |
| `hasil_simulasi.txt` | Keluaran program |
| `laporan_project.docx` | Laporan lengkap (Bab I-V, 11 gambar, 7 tabel) |
| `presentasi_project.pptx` | Presentasi 10 slide |

## Cara menjalankan
1. Pastikan Python 3 terpasang.
2. `python cache_simulator.py` : menjalankan semua pengujian dan menulis ulang berkas CSV/TXT (hanya library standar).
3. `python generate_diagrams.py` : membuat ulang diagram (perlu `pip install matplotlib`).

## Asumsi model
- Alamat adalah alamat byte; alamat blok = alamat // ukuran blok.
- Konfigurasi utama: cache 128 B, blok 16 B (8 line). Direct = 8 x 1, 2-Way = 4 set x 2 way.
- Cache awal kosong; kebijakan penggantian utama LRU.
- Biaya hit = 1 siklus, miss = 10 siklus: asumsi untuk perbandingan relatif, bukan pengukuran CPU fisik. Waktu hit dianggap sama untuk semua desain.
- Workload adalah pola sintetis dan deterministik (seed acak = 42). Hanya akses baca yang dimodelkan.

## Catatan akademik
Angka pada laporan dihasilkan dari kode yang disertakan. Sebelum dikumpulkan, kelompok perlu memahami kode, mengisi nama/NPM/dosen/kampus pada sampul laporan, memastikan referensi benar-benar digunakan, dan menyesuaikan format dengan arahan dosen.
