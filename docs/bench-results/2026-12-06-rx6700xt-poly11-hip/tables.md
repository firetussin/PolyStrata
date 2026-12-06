# Tables (written by tables.py from the raw files; do not edit by hand)

poly.11 numbers are recomputed from `A/*/results.json`, `mirror/*.json`, `needle/*.json`, `memavail.txt` and
`vram.txt` of each config. poly.10 numbers are the rows in `REFERENCE/`, copied unchanged from two earlier exports.
Change = poly.11 against poly.10 run 1 (last night), as in `COMPARE-poly10-poly11.csv`. Medians over 3 runs
(chat: 9 requests; agent: 15 turns). tok/s = tokens per second; s = seconds.

## Qwen4-35B-A3B UD-Q4_K_XL, 64K: poly.11 against two poly.10 runs

| Metric | poly.11 | poly.10 run 1 | poly.10 run 2 | Change |
| --- | ---: | ---: | ---: | ---: |
| Chat, writing (tok/s) | 63.9 | 61.9 | 58.4 | +3.2% |
| Chat, first token (s) | 0.72 | 0.72 | 0.72 | +0.0% |
| 4K prompt, reading (tok/s) | 992.4 | 921.1 | 906.5 | +7.7% |
| 4K prompt, first token (s) | 4.33 | 4.64 | 4.7 | -6.7% |
| 16K prompt, reading (tok/s) | 1,249.4 | 1,050.7 | 1,007.8 | +18.9% |
| 16K prompt, first token (s) | 13.26 | 15.64 | 16.19 | -15.2% |
| 32K prompt, reading (tok/s) | 1,259 | 1,065.8 | 1,018 | +18.1% |
| 32K prompt, first token (s) | 25.95 | 30.52 | 31.52 | -15.0% |
| Agent session, writing (tok/s) | 69.1 | 65.1 | 64.5 | +6.1% |
| Agent turn, first token (s) | 4.25 | 4.56 | 4.76 | -6.8% |
| Agent cache hit (%) | 69.05 | 69.06 | 69.05 | -0.0% |
| 2 clients, total writing (tok/s) | 45.82 | 45.32 | 46.26 | +1.1% |
| mirror.py short, writing, cold (tok/s) | 67.2 | 63.6 | 66.8 | +5.7% |
| mirror.py 24K, reading, cold (tok/s) | 1,134.6 | 966.6 | 954.9 | +17.4% |
| mirror.py 24K, first token, cold (s) | 20.9 | 24.6 | 24.9 | -15.0% |
| mirror.py 24K, first token, warm (s) | 0.4 | 0.4 | 0.4 | +0.0% |
| Needle at 32k (found) | 3/3 | 3/3 | 3/3 |  |
| Peak VRAM (GiB) | 11.63 | 11.63 | 11.63 | +0.0% |
| Peak RAM in use (GB) | 4.79 | 4.28 | 4.52 | +11.9% |

## Qwen3.6-35B-A3B UD-Q4_K_M, 64K, tail skip 6: poly.11 against one poly.10 run

| Metric | poly.11 | poly.10 | Change |
| --- | ---: | ---: | ---: |
| Chat, writing (tok/s) | 95.7 | 98.6 | -2.9% |
| Chat, first token (s) | 0.73 | 0.69 | +5.8% |
| 4K prompt, reading (tok/s) | 1,070.2 | 1,163.4 | -8.0% |
| 4K prompt, first token (s) | 3.95 | 3.78 | +4.5% |
| 16K prompt, reading (tok/s) | 1,142.9 | 1,152.1 | -0.8% |
| 16K prompt, first token (s) | 14.52 | 14.29 | +1.6% |
| 32K prompt, reading (tok/s) | 888.4 | 889.9 | -0.2% |
| 32K prompt, first token (s) | 36.41 | 36.35 | +0.2% |
| Agent session, writing (tok/s) | 91.3 | 89.9 | +1.6% |
| Agent turn, first token (s) | 4.08 | 4.08 | +0.0% |
| Agent cache hit (%) | 68.7 | 68.69 | +0.0% |
| 2 clients, total writing (tok/s) | 59.52 | 64.38 | -7.5% |
| mirror.py short, writing, cold (tok/s) | 100.4 | 93.9 | +6.9% |
| mirror.py 24K, reading, cold (tok/s) | 747.9 | 748.4 | -0.1% |
| mirror.py 24K, first token, cold (s) | 31.6 | 31.7 | -0.3% |
| mirror.py 24K, first token, warm (s) | 0.4 | 0.6 | -33.3% |
| Needle at 32k (found) | 3/3 | 3/3 |  |
| Peak VRAM (GiB) | 11.65 | 11.65 | +0.0% |
| Peak RAM in use (GB) | 3.34 | 2.8 | +19.3% |

## Spread between the two poly.10 Qwen4 runs (same config, same day)

| Metric | poly.10 run 1 | poly.10 run 2 | Difference |
| --- | ---: | ---: | ---: |
| Chat, writing (tok/s) | 61.9 | 58.4 | -5.7% |
| Chat, first token (s) | 0.72 | 0.72 | +0.0% |
| 4K prompt, reading (tok/s) | 921.1 | 906.5 | -1.6% |
| 4K prompt, first token (s) | 4.64 | 4.7 | +1.3% |
| 16K prompt, reading (tok/s) | 1,050.7 | 1,007.8 | -4.1% |
| 16K prompt, first token (s) | 15.64 | 16.19 | +3.5% |
| 32K prompt, reading (tok/s) | 1,065.8 | 1,018 | -4.5% |
| 32K prompt, first token (s) | 30.52 | 31.52 | +3.3% |
| Agent session, writing (tok/s) | 65.1 | 64.5 | -0.9% |
| Agent turn, first token (s) | 4.56 | 4.76 | +4.4% |
| Agent cache hit (%) | 69.06 | 69.05 | -0.0% |
| 2 clients, total writing (tok/s) | 45.32 | 46.26 | +2.1% |

## poly.11 runs in detail (median, with the range over the runs)

| Config | Chat writing (tok/s) | 4K reading | 16K reading | 32K reading | 32K first token (s) | 2 clients (tok/s) |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen4-35B-A3B UD-Q4_K_XL | 63.9 (56.2 to 77.5) | 992.4 (950.3 to 996.0) | 1,249.4 (1,236.2 to 1,252.8) | 1,259 (1,258.8 to 1,266.2) | 25.95 (25.38 to 25.96) | 45.82 (41.99 to 49.13) |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 95.7 (80.7 to 107.4) | 1,070.2 (872.8 to 1,144.1) | 1,142.9 (1,107.4 to 1,147.6) | 888.4 (884.9 to 888.7) | 36.41 (36.11 to 36.60) | 59.52 (57.67 to 60.85) |

## Needle ladder, poly.11 (needle_bench.py, thinking off; 3 depths per step: 10%, 50%, 90%)

| Config | Step | Prompt tokens | Found |
| --- | --- | ---: | ---: |
| Qwen4-35B-A3B UD-Q4_K_XL | 8k | 7,325 to 7,326 | 3/3 |
| Qwen4-35B-A3B UD-Q4_K_XL | 16k | 14,376 to 14,378 | 3/3 |
| Qwen4-35B-A3B UD-Q4_K_XL | 32k | 28,044 to 28,045 | 3/3 |
| Qwen4-35B-A3B UD-Q4_K_XL | 48k | 41,935 to 41,936 | 3/3 |
| Qwen4-35B-A3B UD-Q4_K_XL | 60k | 51,146 to 51,149 | 3/3 |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 8k | 7,314 to 7,315 | 3/3 |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 16k | 14,365 to 14,367 | 3/3 |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 32k | 28,033 to 28,034 | 3/3 |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 48k | 41,924 to 41,925 | 3/3 |
| Qwen3.6-35B-A3B UD-Q4_K_M (tail skip 6) | 60k | 51,135 to 51,138 | 3/3 |

## Check

MATCH: 126 recomputed values against SUMMARY.csv and COMPARE-poly10-poly11.csv, 0 differ.
