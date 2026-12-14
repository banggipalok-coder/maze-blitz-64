# Bitset BFS: 64 Mazes of 120x120 in 258 ms

[![Bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/banggipalok-coder/maze-blitz-64/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/banggipalok-coder/maze-blitz-64/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Solver Python tercepat untuk bounty **64-Maze Blitz**: membaca batch hingga 64 maze
(hingga 120x120) dan menulis jarak terpendek 4-arah dari `S` ke `E` untuk setiap
maze, atau `-1` bila tidak terjangkau. Kasus terburuk terukur — 64 maze 120x120
dalam satu file — selesai dalam **258 ms** (batas per hidden test: 750 ms).

## Algoritma: Bitset BFS hibrida

Setiap maze diubah menjadi satu integer Python raksasa sebagai bitmask grid.
Grid diberi border dinding selebar `W = C + 2`, sehingga ekspansi frontier BFS
cukup empat shift bit tanpa cek batas per sel:

```
frontier = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & remaining
```

- Mask sel terbuka dibangun cepat: baris bytes diterjemahkan dengan
  `bytes.translate` (`#` -> `0`, `.SE` -> `111`), digabung dengan border `0`,
  lalu `int(bits, 2)`.
- Posisi `S`/`E` dicari dari gabungan datar baris lalu dipetakan ke indeks
  berpadding; jumlah iterasi ekspansi sampai frontier menyentuh bit `E` adalah
  jarak terpendek, frontier kosong berarti `-1`.
- `remaining` (sel terbuka yang belum dikunjungi) diperbarui dengan XOR per
  level, menghindari negasi big-int berulang.

Bitset BFS sangat cepat saat frontier lebar, tetapi biaya per levelnya tetap
meski frontier hanya 1 sel — kasus koridor snake panjang (jarak 7258) menjadi
mahal. Karena itu solver **beralih ke BFS per-sel** ketika frontier menyempit
(`bit_count() <= 6` setelah 32 level): mask `remaining` dikonversi menjadi
`bytearray` state (1 = terbuka belum dikunjungi) dan BFS dilanjutkan dengan
antre list berindeks head, tanpa cek batas karena border dinding. Hasilnya:
kedua rezim berjalan pada kecepatan terbaiknya.

Parsing memakai `data.split()` atas bytes; jawaban diakumulasi dalam list dan
digabung sekali per file.

## Harness I/O

`main.py` (root repo, Python 3.13) membaca direktori input dari env
`MAKEFUN_INPUT_DIR` (fallback `/input`) dan output dari `MAKEFUN_OUTPUT_DIR`
(fallback `/output`). Setiap file `*.in` diproses: baris pertama `T`, lalu per
maze baris `R C` diikuti `R` baris grid. Hasil ditulis ke `<id>.out` dengan
stem yang sama, satu jawaban per baris. Dijalankan harness-style sebagai
`python3 -P -s main.py` dari cwd `/`.

Contoh publik terverifikasi persis: input sample menghasilkan `8` dan `-1`.

## Verifikasi dan benchmark (terukur jujur)

Differential test melawan BFS brute-force independen (deque koordinat 2D):

- 600 maze acak (2x2 s.d. 120x120, densitas dinding 0–70%): **0 mismatch**.
- Edge cases: S/E bersebelahan, sudut/tepi, E terkurung, koridor snake
  (jarak 7258), `T=64` dalam satu file, beberapa file `.in` sekaligus, stem
  bertitik: semua cocok.
- Kasus adversarial (dense snake, comb, spiral, snake tak terjangkau, ukuran
  beragam): semua cocok dengan brute-force.

Benchmark harness-style (wall time termasuk start interpreter, min dari 5 run,
64 maze 120x120 per file):

| Kasus | Waktu | Jawaban contoh |
|---|---|---|
| Terbuka, S pojok ke E pojok berlawanan | 97 ms | 238 |
| Acak, densitas dinding ~30% | 63 ms | 85, 130, 83 |
| Acak, S/E di pojok | 97 ms | 240, 238 |
| Snake (jarak 7258) | 228 ms | 7258 |
| Dense snake (jarak 4878) | 258 ms | 4878 |
| Comb / spiral / tak terjangkau | 180–220 ms | 356 / 3542 / -1 |

Semua kasus terburuk berada jauh di bawah batas 0,75 detik per hidden test.

## Lisensi

MIT — lihat [LICENSE](LICENSE).
