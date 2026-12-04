# Gemma 4 26B-A4B on an RX 6700 XT 12 GB (AMD HIP): three sizes, engine 0.1.66

Community measurement, 2026-12-04, PolyStrata v0.2.20-poly.9 with the ready-made rdna2 HIP engine `strata-poly` 0.1.66.
It covers three of the four sizes setup offers: **UD-Q4_K_M**, **UD-Q3_K_M** (the installer's default) and
**QAT-UD-Q4_K_XL**. UD-Q2_K_XL, the low-RAM fallback, was not tested. All results come from one card. Where a figure is noisy, the text says so.

The report has two parts that must not be mixed:

1. **Official tools, setup defaults (32K).** `polystrata.py benchmark` and `tools/strata_bench.py` (the community quick
   check). Each size ran with vision off and with vision on, and each vision-on set includes a one-image smoke test.
2. **Extended context (not a standard suite).** UD-Q4_K_M only: fresh prompts from 4K up to the model's full 262,144-token
   context, in both vision modes.

`strata bench run` was not used, because its draft protocol has no Gemma 4 profile.

This card already has a Gemma 4 UD-Q4_K_M row from the older engine 0.1.45
([2026-11-10](../2026-11-10-community-rx6700xt-poly9/README.md)). The settings differ, so
[the comparison below](#against-this-cards-earlier-report) is not a controlled engine test.

## Setup

- PolyStrata v0.2.20-poly.9 (`b9eced7b`). Engine `strata-poly` 0.1.66, the release's ready-made package
  `strata-poly-linux-x64-hip-rdna2-798eb331d6e15658.tar.gz` (SHA-256 `8fbec6b2…3b55a91`, matching the GitHub asset digest;
  bundled ROCm 10.2.0a20260930).
- That package has no picture reader. For vision-on, the CPU `strata-vision` was compiled from the same poly.9 checkout and used
  as setup configures a CPU reader: up to 300 tokens per picture, 5 threads, no VRAM. Every vision-on load (21 of 21) printed
  "loading the vision encoder" and "ready: … images on"; no vision-off load did (`loads.csv`, `server-starts.txt` per set).
  The reader is elastic: it starts with the first picture, so it actually ran only for the image smoke test.
- Models (all byte sizes and SHA-256 hashes match the pins in poly.9's `setup.py`):

  | Size | File | Bytes | SHA-256 | Draft model | Projector |
  | --- | --- | ---: | --- | --- | --- |
  | UD-Q4_K_M | `unsloth/gemma-4-26B-A4B-it-GGUF` revision `c099eb48` (setup's pin), `gemma-4-26B-A4B-it-UD-Q4_K_M.gguf` | 16,947,541,728 | `f2c28b3d…f63f293f` | `mtp-gemma-4-26B-A4B-it-Q8_0.gguf` (`6326fb9f…`) | `mmproj-F16.gguf` (`418a6d87…`) |
  | UD-Q3_K_M | same repo, revision `c099eb48`, `gemma-4-26B-A4B-it-UD-Q3_K_M.gguf` | 12,728,497,888 | `811882f6…41cdfa052` | same as above | same as above |
  | QAT-UD-Q4_K_XL | `unsloth/gemma-4-26B-A4B-it-qat-GGUF` revision `7b92b5b2`, `gemma-4-26B-A4B-it-qat-UD-Q4_K_XL.gguf` | 14,249,047,104 | `a7c5bc71…d0f5891` | its own `mtp-…-Q8_0.gguf` (`75f58e20…`) | its own `mmproj-F16.gguf` (`d00f211a…`) |

  Full hashes are in `ENV.txt`.
- Configs were written by hand in setup's format, with setup's defaults for this card. `setup.py` itself was not run for these
  sizes. Defaults used: `--max-context 32768`, `--conversation-cache-mib auto` (8,192 MiB, 4 parked conversations), `--kv-whole` and the draft model. Threads and
  VRAM reserve were left to the engine, which chose 7 threads and a 383 MiB reserve.
- PC: Radeon RX 6700 XT 12 GB (gfx1031, RDNA2, PCIe 4.0 x16, 211 W power cap, in-kernel amdgpu; firmware versions in `ENV.txt`), Ryzen 5 3600 (6 cores; the container sees 10 CPUs). The container has
  56 GiB of RAM (about 54 GiB free at start) and runs on an NVMe SSD.
- OS: Debian 13 Linux container on Proxmox VE (kernel 7.0), with the GPU passed through. Python 3.13.5.
- Every server was bound to 127.0.0.1 only, so no other machine could connect, and nothing else used the GPU. The engine logs
  every request it serves, and its per-load counts (`loads.csv`, `engine-requests.csv`) match the benchmark's requests exactly.
  `/metrics` totals are included for the UD-Q3_K_M and QAT sets and the extended runs; for the UD-Q4_K_M sets only the request
  counts were kept.
- Tools:
  - `polystrata.py benchmark` from the poly.9 checkout.
  - `tools/strata_bench.py` from a poly.6 checkout, the same copy used for this card's Groot report (#424). It is byte-identical
    to poly.9's (SHA-256 `ab049046…`). The 2026-11-10 report used an older version of the tool (`aa2672be…`).
- Server configs (paths replaced) are in `configs/`. Environment and method notes are in `ENV.txt`.

## 1. Official tools, setup defaults (32K context)

Experts in VRAM at load, out of 3,840 routed experts:

| Size | Experts in VRAM |
| --- | ---: |
| UD-Q4_K_M | 1,858 (6.5 GiB) |
| UD-Q3_K_M | 2,659 (6.7 GiB) |
| QAT-UD-Q4_K_XL | 2,472 (7.7 GiB) |

### `python polystrata.py benchmark`

The server was freshly loaded before every run. Each set ran 3 times with the default prompts and 3 times with
`--prompt-tokens 24000`. The tool asks for `--think medium` on each request. Values are medians with the range in brackets. "Drafts kept" is accepted over offered, pooled over
the 3 runs. VRAM is the whole card's peak (12 GB card). The tool's RAM column is left out: on Linux it does not include the
mapped model.

Vision off:

| Size | Prompt, tokens | Prefill, tokens/s | Decode, tokens/s | Drafts kept | TTFT, s | Peak VRAM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| UD-Q4_K_M | 23 | 42.5 (42.3–43.0) | 56.7 (55.7–58.2) | 64.0% | 0.68 | 11.62 GiB |
| | 3,040 | 988.4 (984.6–989.8) | 74.6 (68.8–77.5) | 74.2% | 3.12 | 11.60 GiB |
| | 10,662 | 994.7 (990.1–997.2) | 64.3 (63.8–65.8) | 56.2% | 9.08 | 11.61 GiB |
| | 31,065 | 820.6 (820.4–823.4) | 55.4 (48.9–56.2) | 62.0% | 37.87 | 11.61 GiB |
| UD-Q3_K_M | 23 | 48.7 (47.6–48.7) | 63.3 (62.9–64.4) | 56.1% | 0.61 | 11.63 GiB |
| | 3,040 | 1,023.5 (972.3–1,029.8) | 66.6 (66.6–72.5) | 55.3% | 3.07 | 11.58 GiB |
| | 10,662 | 1,068.9 (1,066.1–1,069.0) | 66.4 (63.6–68.2) | 55.4% | 8.98 | 11.58 GiB |
| | 31,065 | 855.3 (854.1–856.3) | 53.8 (53.8–54.0) | 51.0% | 36.38 | 11.58 GiB |
| QAT-UD-Q4_K_XL | 23 | 54.8 (54.5–54.9) | 71.5 (69.4–71.7) | 60.5% | 0.59 | 11.63 GiB |
| | 3,040 | 905.0 (903.2–908.1) | 72.9 (69.2–73.1) | 62.4% | 3.51 | 11.61 GiB |
| | 10,662 | 1,058.1 (1,057.8–1,058.4) | 68.3 (65.0–69.9) | 52.3% | 9.42 | 11.61 GiB |
| | 31,065 | 841.9 (838.7–845.6) | 54.7 (49.2–59.0) | 52.3% | 36.99 | 11.61 GiB |

The 23-token row is from the default-prompt runs. The `--prompt-tokens 24000` runs repeat it, with the same results within
1 tok/s with vision off and within 2.2 tok/s with vision on.

In `polystrata.py benchmark`, vision on matched vision off within noise for every size: prefill within 1% for every prompt of
3K tokens or more, and decode medians up to 3.0 tok/s apart. The share of drafts kept varied more (for example QAT at 31K:
52.3% off, 61.4% on). The CPU reader uses no VRAM and does nothing for text prompts, so this mainly shows that loading it
costs nothing. The full
vision-on tables are in [`tables.md`](tables.md), and the raw JSON is under `official/<size>/vision-on/`.

### `python tools/strata_bench.py --clients 2 --long` (3 runs, the default)

| Size | Vision | Short chat decode | Drafts kept (chat) | Agent session decode | 4K prefill | 16K prefill | 2 clients, total | Failures |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| UD-Q4_K_M | off | 73.0 (64.8–97.0) | 62.4% | 72.6 (59.2–81.1) | 1,056 (1,034–1,165) | 1,044 (962–1,047) | 49.2 | 0 |
| | on | 72.9 (62.3–91.4) | 62.2% | 72.9 (62.0–80.6) | 1,146 (1,054–1,164) | 1,049 (1,047–1,050) | 48.8 | 0 |
| UD-Q3_K_M | off | 74.1 (70.9–104.3) | 60.4% | 80.4 (67.5–98.9) | 1,358 (1,087–1,379) | 1,126 (1,120–1,132) | 46.2 | 0 |
| | on | 76.8 (68.1–104.9) | 62.0% | 78.0 (60.9–92.2) | 1,379 (1,081–1,384) | 1,122 (1,118–1,134) | 46.5 | 0 |
| QAT-UD-Q4_K_XL | off | 84.7 (74.1–104.3) | 64.8% | 75.2 (69.5–87.7) | 1,318 (972–1,339) | 1,116 (1,104–1,122) | 41.0 | 0 |
| | on | 87.3 (78.0–109.8) | 67.0% | 77.6 (72.9–91.4) | 1,316 (983–1,338) | 1,118 (1,102–1,122) | 41.1 | 0 |

All values are tokens/s. The tool skipped its 32K step, because the context is 32K. The agent session's cache hit rate was 68%
for every size.

### Image smoke test (vision on)

One request per size with `docs/media/terminal-monitor.png` from the poly.9 repository (312 prompt tokens), asking what kind of
screen it is and what it shows. All three answered correctly in general terms (a monitoring dashboard for a local LLM server;
QAT read the "Strata Monitor" title) and stopped normally, in 11.7–11.8 s. The questions and answers are in
`official/<size>/vision-on/C-image-smoke/`.

### What stands out

- **QAT-UD-Q4_K_XL writes fastest in a short chat:** 71.5 tok/s (`polystrata.py benchmark`) and 85–87 (strata_bench), against
  57 and 73 for UD-Q4_K_M. It also holds 2,472 experts in VRAM to UD-Q4_K_M's 1,858.
- **UD-Q3_K_M has the highest prefill medians:** 1,358 / 1,379 tok/s (vision off / on) at 4K in strata_bench, 3–5% over QAT,
  with overlapping run ranges; about 1% over QAT at 10K–16K. Its drafts are kept least often in most rows (51–57% in
  `polystrata.py benchmark`).
- **At 31K the three sizes come together:** 821–855 tok/s prefill and 54–55 tok/s decode with vision off (up to
  58 with vision on). The 31K decode ranges are wide
  (for example 48.9–56.2), so differences of a few tok/s there are noise.
- strata_bench's two-client step totalled 41–49 tok/s. The server has one parallel slot (no `--batch`), so the two requests
  run in turn and this is not a concurrency result. The order flips here: QAT has the lowest total (41.0).

### Against this card's earlier report

The [2026-11-10 report](../2026-11-10-community-rx6700xt-poly9/README.md) measured Gemma 4 UD-Q4_K_M with strata_bench on
engine 0.1.45. Besides the engine version, that run differed in several ways: 64K context, 8 workers, a 1,024 MiB reserve, conversation
cache 0, an `--expert-profile` seed, a locally compiled native gfx1031 build on ROCm 7.13 (this report uses the ready-made
package with bundled ROCm 10.2), an older strata_bench (`aa2672be…`), and strata_bench starting the server itself.
The prompts were the same size (4,101 and 16,390 tokens).

| Engine | Short chat decode | 4K prefill | 16K prefill | 32K prefill |
| --- | ---: | ---: | ---: | ---: |
| 0.1.45, 64K settings (Nov 10) | 72.5 (60.7–92.1) | 978 | 985 | 819 |
| 0.1.66, setup defaults at 32K (this report) | 73.0 (64.8–97.0) | 1,056 | 1,044 | not run (32K context) |

Chat decode is unchanged. Prefill is 6–8% higher, but the +8% at 4K is inside this report's own run-to-run spread
(1,034–1,165), so 16K (+6%) is the steadier figure. Agent-session decode was 72.6 tok/s against 67.8. With this many
differences, none of these gaps can be put down to the engine alone.

## 2. Extended context (not a standard suite)

UD-Q4_K_M with the official settings, with only `--max-context` changed. **262,144** (the GGUF's native context) loaded on the
first try. With the full-context KV cache, 601 of 3,840 experts fit in VRAM (2.1 GiB), against 1,858 at 32K.

Fresh prompts came from strata_bench's own prompt runner, stepped by a small wrapper (`extended.py`, included) that replaces
the tool's suite loop and records `/metrics` per step: 3 runs each from 4K to 128K, and 1 run each above that. Replacing the
loop also skipped the tool's warm-up, which calibrates words per token. So every prompt came out about 9% under its target
(the "4K" step is 3,748 tokens, where strata_bench's calibrated 4K is 4,101), and each mode's first 4K request was the first
after load (951 and 956 tok/s, against 995–1,020 for the others). The table gives the tokens actually read. Values are the
engine's per-request lines. Decode comes from 24-token answers, so treat it as noisy.

| Prompt, tokens | Runs | Prefill, tokens/s | Prefill time | Decode, tokens/s |
| ---: | ---: | ---: | ---: | ---: |
| 3,748 | 3 | 1,008 (951–1,020) | 4 s | 51 (29–53) |
| 14,920 | 3 | 1,042 (1,039–1,047) | 14 s | 54 (53–54) |
| 29,814 | 3 | 856 (849–872) | 35 s | 45 (43–46) |
| 59,603 | 3 | 619 (610–629) | 96 s | 38 (35–41) |
| 119,182 | 3 | 398 (397–400) | 5.0 min | 26 (26–33) |
| 178,761 | 1 | 292 | 10.2 min | 27 |
| 238,066 | 1 | 230 | 17.3 min | 17 |
| 249,017 | 1 | 221 | 18.8 min | 16 |

Vision off is shown. Vision on is the same within 2% for prefill at every step. Its table is in [`tables.md`](tables.md).

The largest prompt that completed has 249,017 tokens. The last step asked for 273,890 tokens
of filler, but for the reason above that text came to fewer Gemma tokens. So 262,144 is the context that loaded, not a measured near-262K prompt. There were no failures.

## Not measured

- One card only, and one set of 3 runs per configuration. UD-Q2_K_XL was not tested.
- Extended context was run for UD-Q4_K_M only, and without the tool's calibration (see section 2).
- Measured on v0.2.20-poly.9. v0.2.20-poly.10, with a new rdna2 package, was released during the runs and is not covered.
- No quality or accuracy scoring. The image test is a single smoke check.
- Whole-machine RAM was not measured. The tool's RAM column on Linux leaves out the mapped model.
- `STRATA_FATTN`/`FDEC` were not tried, and no tuning was done: this report uses setup defaults only.
- The UD-Q3_K_M and QAT runs and both extended runs had no API key on the server (it was bound to localhost). The UD-Q4_K_M
  official runs had one. That should not affect the speed.
- strata_bench wrote no engine-log excerpt: it does that only when it starts the server itself, and every run here used `--url`
  against a running server.
- strata_bench's own README text says "the install's own configuration, unchanged" and "not a git checkout". That is the
  tool's generated text: configs were written by hand in setup's format, and the tool ran from a poly.6 checkout copy.
- strata_bench's machine block shows `"drafting": "off"` under `engine_info`, while the engine's per-request counters show
  drafts offered and accepted in every run. The tables use the counters. The same card's Groot report (#424) shows the same field.

## Files

| Path | Contents |
| --- | --- |
| `official/<size>/vision-{off,on}/A-polystrata-benchmark/` | 6 raw `polystrata.py benchmark` runs per size and mode (JSON and console text each) |
| `official/<size>/vision-{off,on}/B-strata_bench/` | strata_bench's `README.md`, `results.json` and console output |
| `official/<size>/vision-on/C-image-smoke/` | Image question and answer |
| `official/<size>/vision-{off,on}/engine-requests.csv` | The engine's per-request lines, with drafts accepted and offered (loads 1–3 A default, 4–6 A 24000, 7 B and, for vision on, the image test) |
| `official/<size>/vision-{off,on}/loads.csv`, `server-starts.txt` | Each load's start time, request count and vision state, and the server's own start lines (scrubbed) |
| `official/{UD-Q3_K_M,QAT-UD-Q4_K_XL}/*/metrics-totals-after-B.json` | Server `/metrics` totals after each strata_bench run |
| `official/<size>/vision-{off,on}/experts-at-load.txt` | Experts placed in VRAM at each load |
| `extended/extended.py` | The wrapper used for section 2 |
| `extended/UD-Q4_K_M/vision-{off,on}/` | strata_bench results and console output, per-request engine timings (CSV), `/metrics` before and after each step, max-context note |
| `configs/` | Each server config, with paths replaced |
| `ENV.txt` | Versions, hashes, hardware and method notes |
| `tables.md` | Every table, generated from the raw files |
| `SHA256SUMS` | Checksums of every raw file (not this README or `tables.md`) |
