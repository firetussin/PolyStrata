# Groot 19B-A3B 261023 Q4_K_M on an RX 6700 XT 12 GB (AMD HIP)

First AMD measurement of Groot on `strata-poly`, 2026-12-03. All results are from one card. They are measurements, not
estimates; where a figure is approximate or noisy, the text says so.

The report has three parts that must not be mixed:

1. **Official tools, setup defaults.** `polystrata.py benchmark`, the command used for the RTX 5060 and RTX 4070 Laptop
   tables in [docs/models/groot.md](../../models/groot.md), and `tools/strata_bench.py`, the community quick speed check.
   Both were run with vision off and with vision on. A one-image smoke test was added in vision-on mode.
2. **Extended context (not a standard suite).** Fresh prompts from 4K tokens up to the model's full 262,144-token
   context, in both vision modes.
3. **64K practical config and tuning (nonstandard settings).** A 64K context with 256-token answers and a planted-fact
   recall check. Then one change at a time (`--kv q8_0`, `STRATA_HIP_SPLIT_ATTEND=2`, `--prompt-batch 2048`,
   `--vram-reserve-mib 512`, `--threads 6`), and then the changes that helped, combined.

`strata bench run` was not used. Its draft protocol covers only the Qwen3.8 Flash-Next profile.

## Setup

- Model: `GrootTeam_Groot-19B-A3B-261023-Q4_K_M.gguf` (bartowski, revision `0025df0d`), 12,484,339,584 bytes, SHA-256
  `c941e12a231b40b8fb9f6ad7f6601878d72db39c2c62aefb185fbe5c7d0c2e29`. Projector: `mmproj-GrootTeam_Groot-19B-A3B-261023-bf16.gguf`,
  SHA-256 `0140cef0473d63595a030c68b75b2c8d110bb623bb12ae5993c0cfdfb2d2b0a7`. Both match setup's pinned hashes and were installed
  with `setup.py --family groot --model Q4_K_M`. MTP is the GGUF's embedded nextn block.
- PolyStrata v0.2.20-poly.9 (`b9eced7b`). Engine `strata-poly` 0.1.66 is the ready-made AMD HIP package for rdna2
  (`strata-poly-linux-x64-hip-rdna2-798eb331d6e15658.tar.gz`, bundled ROCm 10.2.0a20260930).
- That package has no picture reader. For vision-on, the CPU `strata-vision` was compiled locally from the same poly.9 tag
  and used with PolyStrata's CPU defaults: 300 tokens per picture, 6 threads, starts on the first picture.
- PC: Radeon RX 6700 XT 12 GB (gfx1031, RDNA2), Ryzen 5 3600 (6 cores; the container sees 10 CPUs). The container has
  56 GiB of RAM and runs on an NVMe SSD.
- OS: Debian 13 Linux container on Proxmox VE (kernel 7.0), with the GPU passed through.
- The server's port was blocked to other machines for the whole session. `/metrics` request counts confirm that nothing but
  the benchmark sent requests.
- Tools:
  - `polystrata.py benchmark` from the poly.9 checkout.
  - `tools/strata_bench.py` from a poly.6 checkout. It is byte-identical to poly.9's (SHA-256 `ab049046…`).
  - Part 3 used a small script of our own, described there.
- Server configs (paths replaced) are in `configs/`. Environment and method notes are in `ENV.txt`.

## 1. Official tools, setup defaults (32K context)

Settings: setup's defaults for Groot. Context 32,768, `--kv-whole`, conversation cache `auto`. Threads and VRAM reserve
were left to the engine, which picked 7 threads and a 383 MiB reserve. At load, 4,356 of 5,248 routed experts were in VRAM
(7.7 GiB).

### `python polystrata.py benchmark` (as in groot.md)

The server was freshly loaded before each run, and each set ran 3 times. Values are medians with the range in brackets.
MTP kept is accepted over offered, pooled over the 3 runs. VRAM is the whole card's peak.

Vision off, default prompts (matching the RTX 5060 Laptop table):

| Prompt, tokens | Prefill, tokens/s | Decode, tokens/s | MTP kept | TTFT, s | Peak VRAM |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 | 101.1 (97.3–101.7) | 68.3 (64.7–68.6) | 57.9% | 0.36 | 11.63 GiB |
| 2,949 | 1,231.2 (1,228.0–1,234.7) | 92.1 (90.9–92.9) | 68.8% | 2.51 | 11.57 GiB |
| 10,329 | 1,258.2 (1,257.7–1,260.1) | 87.4 (85.4–90.3) | 69.3% | 7.36 | 11.57 GiB |

Vision off, `--prompt-tokens 24000` (matching the RTX 4070 Laptop table):

| Prompt, tokens | Prefill, tokens/s | Decode, tokens/s | MTP kept | TTFT, s | Peak VRAM |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 | 100.2 (98.5–102.3) | 67.2 (65.9–67.6) | 53.6% | 0.36 | 11.63 GiB |
| 31,834 | 901.3 (898.3–903.9) | 61.3 (61.2–65.6) | 61.0% | 35.48 (35.34–35.56) | 11.57 GiB |

Vision on, same two sets:

| Prompt, tokens | Prefill, tokens/s | Decode, tokens/s | MTP kept | TTFT, s | Peak VRAM |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 (default set) | 102.2 (94.4–105.9) | 68.1 (65.5–72.2) | 59.5% | 0.35 | 11.63 GiB |
| 2,949 | 1,234.4 (1,149.8–1,236.1) | 94.0 (92.4–94.3) | 72.6% | 2.50 | 11.57 GiB |
| 10,329 | 1,264.7 (1,263.6–1,265.6) | 90.4 (88.2–90.5) | 70.8% | 7.33 | 11.57 GiB |
| 23 (24000 set) | 100.6 (99.4–102.9) | 67.4 (65.5–70.4) | 56.2% | 0.36 | 11.63 GiB |
| 31,834 | 905.9 (900.1–907.1) | 61.3 (59.1–67.4) | 62.0% | 35.39 (35.34–35.51) | 11.57 GiB |

Notes:

- The tool asks for 256 tokens with thinking "medium". Here every answer ended before the cap (76–157 tokens). Decode
  includes thinking.
- Memory: the tool's own "RAM GiB" column reads 0.9–1.6 GiB on Linux. It leaves out the memory-mapped model, so it can't
  be compared with the whole-machine Windows figures in groot.md. Measured separately, the Groot processes (engine,
  server and reader) peaked at 12.26 GiB resident during the 24000 set, in both modes (vision on: runs 2–3 only; sampling started later). That figure is for the processes
  only, not the whole machine.
- Vision on and vision off are the same within run-to-run noise. On a 12 GB card, setup puts the reader on the CPU, so it
  takes no VRAM and does nothing until a picture arrives.

### `python tools/strata_bench.py --clients 2 --long` (3 runs, the default)

Same server config. Medians with ranges; the full reports are in `official/*/B-strata_bench/`.

| | Vision off | Vision on |
| --- | ---: | ---: |
| Short chat decode, tokens/s | 88.4 (82.4–121.7) | 87.2 (80.8–123.7) |
| Short chat first token, s | 0.91 | 0.92 |
| 4K prompt read, tokens/s | 1,655 (1,334–1,679) | 1,665 (1,332–1,675) |
| 16K prompt read, tokens/s | 1,253 (1,252–1,255) | 1,249 (1,247–1,252) |
| Agent turn decode, tokens/s | 90.2 (75.3–103.7) | 88.3 (72.3–97.0) |
| Agent turn first token, s | 3.66 | 3.67 |
| Agent cache hit over follow-up turns | 68.6% | 68.6% |
| 2 clients at once, total tokens/s | 52.1, 0 errors | 53.4, 0 errors |

The 32K prompt was skipped: a 32,768-token context leaves no room for it.

### Image smoke test (vision on)

The image was this repository's own `docs/media/terminal-monitor.png` (2964×1418), with the question "Describe this image
in two or three sentences". Groot answered in 5.1 s (311 prompt tokens, 173 generated) and correctly gave the screen
type, model name, state, VRAM 10.4/12 GB, 3,099 experts, 59 °C, 116 W, RAM 47.7/63 GB and the 30% context fill. One
error: it called the 96% GPU load "CPU load" (the CPU shows 92%). One picture is a smoke test, not an accuracy result.
The answer is in `official/vision-on/C-image-smoke/`.

## 2. Extended context (not a standard suite)

Server: the same flags as part 3's baseline (`--kv-whole --threads 8 --vram-reserve-mib 1024 --conversation-cache-mib 4096`),
with `--max-context 262144`. At load, 1,275 of 5,248 routed experts were in VRAM (2.2 GiB). The rest of the card holds
the full-context KV cache.

The full 262,144 context loaded and ran in both modes. The largest fresh prompt, 261,487 tokens (99.75% of the
context), completed. Prompts came from strata_bench's prompt routine, fresh each time with no reuse, and asked for
24-token answers. The decode column is therefore noisy and only shows the trend.

| Prompt, tokens | Runs | Prefill, tokens/s | First token | Decode, tokens/s (24 tokens) |
| ---: | ---: | ---: | ---: | ---: |
| 3,939 | 3 | 1,442.5 (1,408.3–1,443.4) | 2.9 s | 53.2 (32.2–56.1) |
| 15,716 | 3 | 1,253.3 (1,251.6–1,255.2) | 12.7 s | 51.0 (45.8–58.1) |
| 31,373 | 3 | 940.8 (939.9–945.9) | 33.5 s | 47.6 (45.1–49.0) |
| 62,691 | 3 | 616.0 (615.7–617.3) | 102 s | 34.9 (33.9–40.4) |
| 125,277 | 3 | 362.6 (362.3–362.9) | 346 s (5.8 min) | 24.7 (24.0–26.1) |
| 187,757 | 1 | 256.6 | 732 s (12.2 min) | 18.0 |
| 249,993 | 1 | 199.0 | 1,256 s (20.9 min) | 14.1 |
| 261,487 | 1 | 191.0 | 1,369 s (22.8 min) | 14.1 |

That table is vision off. Vision on matched within about 1% on prefill at every step (`extended/vision-on/`). The
Groot processes peaked at 18.5 GiB resident during the steps.

- Each doubling of the prompt roughly triples the time to the first token (×2.6 from 16K to 31K, rising to ×3.6 from
  125K to 250K).
- strata_bench sizes prompts from words. At these lengths it landed about 4.5% under target: its "262,144" step
  produced 249,993 tokens. A separate fill step, with the size checked by the server, confirmed 261,487.
- The figures above come from strata_bench's console output, which lists every request, and from per-request timings
  taken from the engine log (`engine-decode-mtp.csv`). Both are included; the raw engine log is not. Our wrapper for this prompts-only run didn't return the suite's results, so there is no `results.json` for
  part 2. That was a mistake on our side, not a strata_bench bug.
- This shows that Groot can read 262K on 12 GB. It does not show long-context recall at that length; recall was checked
  only at 60K, in part 3.

## 3. 64K practical config and tuning (nonstandard settings)

Vision off. Each config is a fresh load. This part doesn't use strata_bench. A small script sends streaming requests and
reads prefill, decode and MTP from the engine's own per-request log line. Prompts are this repository's docs, with a
unique tag at the start so nothing is reused from the cache. Answers are 256 tokens with thinking off. Token counts are
the server's: the "~30K" and "~63K" rows are 29,919 and 62,573 tokens.

Baseline: the same flags as part 2, with `--max-context 65536`. At load, 3,613 of 5,248 experts were in VRAM (6.4 GiB).
The baseline ran 3 times; each tuning config ran twice.

| Config (change from baseline) | Experts in VRAM | ~30K read, each run | ~30K decode, each run | ~63K read, tokens/s | ~63K first token, s | ~63K decode, each run | ~63K MTP kept | Recall at 60K |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: | --- |
| Baseline | 3,613 (6.4 GiB) | 973 / 915 / 914 | 56.5 / 74.7 / 76.7 | 594 | 105.4 | 54.9 / 57.1 / 56.2 | 74.6% | 3/3 |
| `--kv q8_0` | 3,976 (7.0 GiB) | 970 / 915 | 62.6 / 66.5 | 593 | 105.5 | 50.6 / 53.5 | 72.4% | |
| `--kv q8_0` + `STRATA_HIP_SPLIT_ATTEND=2` | 3,976 (7.0 GiB) | 968 / 917 | 71.0 / 82.1 | 593 | 105.5 | **80.5 / 76.1** | 72.5% | |
| `--prompt-batch 2048` | 3,392 (6.0 GiB) | 990 / 964 | 57.7 / 78.1 | 613 | 102.1 | 54.7 / 49.7 | 68.3% | |
| `--vram-reserve-mib 512` | 3,896 (6.9 GiB) | 975 / 917 | 58.8 / 71.4 | 595 | 105.2 | 57.5 / 50.0 | 68.8% | |
| `--threads 6` | 3,613 (6.4 GiB) | 968 / 917 | 62.6 / 73.3 | 595 | 105.3 | 57.8 / 56.7 | 76.5% | |
| Combined A: `--kv q8_0` + split-attend 2 | 3,976 (7.0 GiB) | 973 / 919 | 69.6 / 92.5 | 594 | 105.4 | **79.0 / 77.3** | 71.8% | 3/3 |
| Combined B: A + `--prompt-batch 2048` | 3,755 (6.6 GiB) | 991 / 963 | 67.4 / 91.8 | 612 | 102.2 | **76.4 / 78.7** | 73.0% | 3/3 |

What it shows:

- **`STRATA_HIP_SPLIT_ATTEND=2` with `--kv q8_0` raised decode after a 63K prompt from about 56 to about 78 tokens/s
  (+40%), with prefill unchanged.** That was the only clear win.
  - `--kv q8_0` alone gave no decode gain, even with about 360 more experts in VRAM. It is needed only because split-attend
    applies to a Q8_0 cache.
  - AMD_HIP.md documents this switch on an RX 5700 XT (RDNA1) and says the RDNA2 packages are untested on real cards.
    These are the first RDNA2 (gfx1031) numbers, with the prebuilt rdna2 engine.
  - `=1`, the exact path, was not tested; `=2` uses int8 query dot products.
  - The engine log and process environment (not included) confirm the variable was set; see `ENV.txt`.
- `--prompt-batch 2048` read about 3% faster and reached the first token about 3 s sooner at 63K, but left about 220
  fewer experts in VRAM. On its own, decode looked slightly lower, but that is within noise at 2 runs. Combined with A,
  decode was the same (B ≈ A).
- According to the engine log (not included), `--vram-reserve-mib 512` ran without faults or low-free warnings (card peak 11.45 of 12 GiB), but gained nothing.
  `--threads 6` against 8 also made no difference.
- Recall: three planted facts at the start, middle and end of a 60,348-token prompt, with thinking high. All three were
  recalled correctly in all three configs: word for word in the baseline, while A and B reworded the middle fact slightly. So split-attend `=2` and the Q8_0 cache did not break this
  check. It is one prompt per config, not a quality evaluation.
- Every config's first ~30K request after a fresh load was slower to decode (56–71 tokens/s) than its second (66–93),
  apparently from the expert cache warming up. Compare configs on the ~63K rows.
- Per config, the Groot processes peaked at 13.5–14.9 GiB resident, and the card at 11.0–11.5 GiB.

The best tested 64K setting on this card is `--max-context 65536 --kv q8_0 --prompt-batch 2048` with
`STRATA_HIP_SPLIT_ATTEND=2`. That is on top of the baseline flags above. It is nonstandard, and the evidence is the
2-run measurements above.

## Not measured

- Q6_K and Q8_0.
- `strata bench run`.
- `STRATA_HIP_SPLIT_ATTEND=1`.
- Split-attend at 128K–262K.
- Recall beyond 60K.
- Accuracy on any task benchmark.
- Whole-machine RAM.
- Windows.
- Other AMD cards.

## Files

| Path | Contents |
| --- | --- |
| `official/vision-{off,on}/A-polystrata-benchmark/` | The 12 raw `polystrata.py benchmark` JSON outputs |
| `official/vision-{off,on}/B-strata_bench/` | strata_bench's `README.md`, `results.json` and console output |
| `official/vision-on/C-image-smoke/` | Image question, answer and check |
| `extended/vision-{off,on}/` | strata_bench console output (every request), per-request engine timings (CSV), `/metrics` before and after each step, max-context note |
| `practical-64k/`, `tuned-64k/<config>/` | Per-request results and answers, engine timings, experts at load |
| `memory-summary.csv` | Per-run peaks: process RSS, card VRAM, and container cgroup (context only; it includes other cached files) |
| `configs/` | Each server config, with paths replaced |
| `ENV.txt` | Versions, hashes, hardware and method notes |
