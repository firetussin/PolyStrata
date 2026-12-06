# poly.11 on a physical RX 6700 XT: the rdna2 HIP package, and Qwen4 and Qwen3.6 at 64K against poly.10

Measured on 2026-12-06 (UTC) with PolyStrata v0.2.20-poly.11 and its ready-made Linux HIP engine for RDNA2. The
poly.11 release notes say the HIP packages were built and checked for missing libraries, but not run on a physical
AMD card before release. This report runs the rdna2 package on one, and compares two models with poly.10 on the same
PC. All configs are the ones poly.11's `setup.py` writes, with no hand edits.

## The result in short

- **The rdna2 package works on the card.** The download matches the release's SHA-256. The installed engine is
  file-for-file the same as the tarball (465 files). No library is missing. The first load answered a short chat.
- **Qwen4-35B-A3B UD-Q4_K_XL reads long prompts 17% to 19% faster than on poly.10.** At 32K: 1,259 tok/s against
  1,066 and 1,018 tok/s in two poly.10 runs; the first token comes after 26.0 s instead of 30.5 s and 31.5 s. The
  24K prompt of `mirror.py` shows the same (+17%). Expert placement was the same on all three loads, so the gain does
  not come from more experts in VRAM.
- **Qwen4 writing speed did not change** beyond the 4% to 6% spread between the two poly.10 runs.
- **Qwen3.6-35B-A3B UD-Q4_K_M did not change** within the noise. Two rows are lower (4K prompt -8%, two clients
  -7.5%), but they are unconfirmed: poly.10 has only one run of this config, and the poly.11 4K runs alone spread
  from 873 to 1,144 tok/s.
- **Recall:** every needle was found on both versions (Qwen4 and Qwen3.6, 3 of 3 at 32k, 15 of 15 on the 8k to 60k
  ladder in poly.11).

The Qwen4 prompt gain is consistent with the new eight-head QSA prompt-attention kernel in poly.11 (#470). That
kernel is Qwen4-only, and it is in the HIP engine too: `engine/src/poly/qwen4.cu` is built for every backend, and
the eight-head launch has no HIP guard. Qwen3.6 does not use it, and its prompt speed did not move. We did not turn
the kernel off to test it, so the cause is not isolated.

## Headline numbers

Medians of 3 runs (chat: 9 requests). poly.10 Qwen4 has two runs of the same config; the difference between them
is the run-to-run spread on this PC. tok/s = tokens per second.

| Qwen4-35B-A3B UD-Q4_K_XL, 64K | poly.11 | poly.10 run 1 | poly.10 run 2 | poly.11 vs run 1 |
| --- | ---: | ---: | ---: | ---: |
| 16K prompt, reading (tok/s) | 1,249 | 1,051 | 1,008 | +18.9% |
| 32K prompt, reading (tok/s) | 1,259 | 1,066 | 1,018 | +18.1% |
| 32K prompt, first token (s) | 26.0 | 30.5 | 31.5 | -15.0% |
| 24K prompt (`mirror.py`), reading (tok/s) | 1,135 | 967 | 955 | +17.4% |
| 4K prompt, reading (tok/s) | 992 | 921 | 907 | +7.7% |
| Chat, writing (tok/s) | 63.9 | 61.9 | 58.4 | +3.2% |
| Agent session, writing (tok/s) | 69.1 | 65.1 | 64.5 | +6.1% |

| Qwen3.6-35B-A3B UD-Q4_K_M, 64K, tail skip 6 | poly.11 | poly.10 (one run) | Change |
| --- | ---: | ---: | ---: |
| 4K prompt, reading (tok/s) | 1,070 | 1,163 | -8.0% (unconfirmed) |
| 16K prompt, reading (tok/s) | 1,143 | 1,152 | -0.8% |
| 32K prompt, reading (tok/s) | 888 | 890 | -0.2% |
| Chat, writing (tok/s) | 95.7 | 98.6 | -2.9% |
| Agent session, writing (tok/s) | 91.3 | 89.9 | +1.6% |
| 2 clients, total writing (tok/s) | 59.5 | 64.4 | -7.5% (unconfirmed) |

Every table, with all rows, is in [tables.md](tables.md). [tables.py](tables.py) writes it from the raw files and
checks it against `SUMMARY.csv` and `COMPARE-poly10-poly11.csv` (126 values, all match).

**How to read the comparison.** The two poly.10 Qwen4 runs differ by 4% to 6% (chat 61.9 against 58.4 tok/s, 32K
prompt 1,066 against 1,018 tok/s). We treat any poly.11 difference under about 6% as no change. The Qwen4 prompt
gain at 16K, 32K and 24K is about three times that spread, and poly.11 is faster than both poly.10 runs.

## The package check

Files in [PACKAGE/](PACKAGE/).

| Check | Result |
| --- | --- |
| Asset | `strata-poly-linux-x64-hip-rdna2-e46c569f3d3b738d.tar.gz`, 178,370,649 bytes |
| SHA-256 | `85d32559…cb5d`, the same as in the release notes ([asset-sha256.txt](PACKAGE/asset-sha256.txt)) |
| Installed engine against the tarball | identical, 465 files ([engine-vs-asset.txt](PACKAGE/engine-vs-asset.txt)) |
| `BUILD.json` | version 0.1.66, src `e46c569f3d3b738d`, gfx1030 / gfx1031 / gfx1032, ROCm 10.2.0a20260930 bundled, vision none |
| `strata-poly --help` | exit 2, which setup accepts as "starts" |
| Missing libraries (`ldd`) | 0; the container's glibc is 2.41 |
| First load on the card | `/health` ok; 3,197 of 10,496 experts in VRAM; a short chat at temperature 0 answered "ready"; no errors in the engine log ([card-check.txt](PACKAGE/card-check.txt)) |

**Why setup prints "NOT verified".** The setup logs ([setup-console-qwen4.txt](PACKAGE/setup-console-qwen4.txt))
contain: "could not get a SHA-256 for strata-poly-linux-x64-hip-rdna2-e46c569f3d3b738d.tar.gz from GitHub (offline,
rate limited, or not a release URL), so it was NOT verified." This is expected here. Setup was pointed at a local
folder holding the tarball we had already checked (`STRATA_POLY_PREBUILT_URL`, which `setup.py` allows to be "another
folder, a local one too"). For a folder, setup has no published digest to compare with, so it warns and installs the
file anyway (`terminal/setup.py`, the "no published digest" branch). We checked the SHA-256 ourselves before, and
compared the installed files with the tarball after.

The engine version string is 0.1.66 in both poly.10 and poly.11. The engine files are not the same: poly.10's rdna2
package is src `da0e075dee237a14`, poly.11's is `e46c569f3d3b738d`.

## Setup

- **Software.** PolyStrata v0.2.20-poly.11, source commit `7cef9524a`, installed beside poly.10 with its own folders.
  poly.10 is tag `df2c3ff3`, rdna2 package src `da0e075dee237a14`.
- **Configs.** `setup.py --yes --no-start --host 127.0.0.1 --port 8099` with:
  - `--family qwen4 --model UD-Q4_K_XL --context 65536` → `--max-context 65536 --expert-profile … --conversation-cache-mib auto --kv-whole`
  - `--family qwen36 --model UD-Q4_K_M --context 65536` → the same plus `--tail-skip 6`, which is setup's default for
    Qwen3.6 (`"tail_skip": 6` in the qwen36 family in `setup.py`). Tail skip leaves out a few low-ranked experts that
    are not in VRAM. It trades a little accuracy for speed.
  - The flags are the same as poly.10's setup wrote for the same arguments (compare the launch lines in
    [LOADLINES.txt](LOADLINES.txt)).
- **Model files** are the same files poly.10 used; setup accepted them by their pinned SHA-256.
- **Expert profile.** The engine writes this file back while it runs, so each config started from a saved copy:
  Qwen4 from the same copy as poly.10 run 2, Qwen3.6 from the state after the poly.10 run
  ([run/profiles.sha256](run/profiles.sha256)).
- **Drafting.** The embedded MTP drafter was on (the engine default) in every run, poly.10 included: the engine logs
  show accepted drafts. poly.11 accepted 4,356 of 5,618 drafts on Qwen4 (78%) and 10,201 of 11,878 on Qwen3.6 (86%).

## Method

One server load per config. All tools ran against it in this order, and every tool exited 0:

1. `terminal/tools/strata_bench.py --clients 2 --long` (3 runs). Order inside: chat, 4K, 16K, agent session (6
   turns, four tools), two clients at once, 32K. This tool turns thinking off in every request
   (`reasoning_effort: "none"` and `enable_thinking: false`; see `chat()` in the file). The file is the same in
   poly.10 and poly.11.
2. `mirror.py`, a host script that sends the same requests as `polystrata.py benchmark` (same prompts, same body) and
   times them: 3 times with 2,000- and 8,000-token prompts, 3 times with a 24,000-token prompt. Run 1 is cold, runs 2
   and 3 reuse the cached prompt. Like `polystrata.py benchmark`, it sends no thinking setting, so the model's chat
   template default applies. The script is not in this folder; it is the same file the poly.10 runs used.
3. `terminal/tools/needle_bench.py`: 32k at depths 10%, 50% and 90%, then a ladder of 8k, 16k, 32k, 48k and 60k. It
   sizes the text by characters, so the steps are shorter in tokens (60k is about 51K tokens; see `prompt_tokens`).
   Thinking is off in its requests.
4. `run/demo.py`: 5 fixed prompts at temperature 0, with no thinking field (the server default). Replies are in
   `*/demo/`; [DEMO-DIFF.csv](DEMO-DIFF.csv) compares them with poly.10.

The `thinking` column in `SUMMARY.csv` describes what the server does when a request sends no thinking setting. That
applies to `mirror.py` and `demo.py`. `strata_bench.py` and `needle_bench.py` turn thinking off themselves.

Guards during the runs: free RAM below 4 GiB, low disk, and engine error lines would have stopped the job. None
triggered ([FAILURES.txt](FAILURES.txt)). Nothing else used the GPU.

## Hardware

| Part | |
| --- | --- |
| GPU | AMD Radeon RX 6700 XT 12 GB (gfx1031), PCIe 4.0 x16 |
| CPU | AMD Ryzen 5 3600, 6 cores (10 threads given to the container) |
| RAM | 56 GiB given to the container |
| Storage | Intel SSDPEKNW010T8 NVMe |
| System | Debian 13 Linux container on Proxmox (kernel 7.0.14), ROCm bundled with the engine |

## Caveats

- **One PC, one day.** poly.10 Qwen4 has two runs; poly.10 Qwen3.6 has one. A Qwen3.6 change under about 8% is not
  confirmed by this report.
- **The cause of the Qwen4 prompt gain is not isolated.** It fits #470 (see above). Other poly.11 changes that reach
  this card: the AVX2 several-row CPU expert kernels (#468, on by default, the same bits), router NaN guards (#418,
  #483), and the long-context fixes of #444 (which the release notes describe for 80K and longer; these runs stay
  under 64K). Qwen4's GPU prompt row tables (#463) are CUDA only (`#if !defined(STRATA_USE_HIP)` in
  `engine/src/poly/qwen4.cpp`). `--stage-next` (#462) is opt-in, and setup does not pass it; it was not used.
- **Side load on the host during part of the poly.11 Qwen4 run.** For about 8 s the host did other work: a ~4 s
  single-core tokenizer calibration at 06:31:50-54Z, and a SHA-256 of two engine folders at 06:32:16-20Z. By the
  engine log's timestamps, the first overlaps the third agent session, and the second overlaps the two-client rounds.
  The 4K and 16K rows had finished before, and the 32K row ran after. So the Qwen4 agent and two-client rows may
  slightly understate poly.11; the prompt rows are clean.
- **Two poly.10 needle timings are not clean.** In `REFERENCE/NEEDLE-LADDER-poly10-ts0-today.csv`, the 60k at 10%
  and 60k at 50% cells overlapped a git clone and a 2 s tar on the host. Both needles were found, but do not use
  their seconds.
- **`mirror.py` replies may stop while still thinking.** It asks for 256 new tokens and sends no thinking setting,
  so some replies end inside the thinking part (the server log says so). Its writing speed counts those tokens all
  the same; its reading speed is not affected.
- **Demo replies differ from poly.10's,** but two poly.10 runs of the same config also differ from each other (some
  experts run on the CPU, and the results are not bit-for-bit repeatable here). The tool call is identical in all of
  them. [DEMO-DIFF.csv](DEMO-DIFF.csv) has the poly.10-against-poly.10 rows as the reference.
- **Load time is not compared.** poly.11 loaded Qwen4 in 6.6 s and poly.10 in 26.0 s and 29.5 s, but the model
  files were already in the page cache for poly.11. We do not count this as an engine difference.
- **Peak RAM** is the container's (memory in use at its highest, from `MemAvailable`), not the engine's alone, so
  its +12% (Qwen4) and +19% (Qwen3.6) rows are not engine results by themselves.
- **`SUMMARY.csv` says "drafting off" for poly.10 run 1.** That label came from the engine's `/info` `drafting`
  field, which also says "off" in the poly.11 runs while drafts are accepted. The engine logs of all three Qwen4
  runs show accepted drafts.
- **Qwen3.6 here is setup's default config, not a tuned one.** It is the file and flags a fresh setup writes (64K,
  tail skip 6, conversation cache auto).

## Files

- `PACKAGE/`: asset SHA-256, `BUILD.json`, the 465-file comparison, `--help` and `ldd` results, setup logs, the first
  load on the card.
- `P11-qwen4-q4kxl/`, `P11-qwen36-q4km/`: one folder per config: `setup/` (setup log, the config it wrote, the
  launch script), `A/` (`strata_bench.py` output and `results.json`), `mirror/`, `needle/`, `demo/`, `metrics/`,
  `journal/`, `engine.log`, `loads.csv`, `memavail.txt`, `vram.txt`, `LABEL.txt`.
- `REFERENCE/`: the poly.10 rows and engine logs, copied unchanged from two earlier exports (their SHA-256s are in
  `REFERENCE/README.txt`).
- `SUMMARY.csv`, `COMPARE-poly10-poly11.csv`, `MIRROR.csv`, `NEEDLE.csv`, `NEEDLE-LADDER.csv`, `DEMO.csv`,
  `DEMO-DIFF.csv`, `LOADLINES.txt`, `ENV.txt`, `FAILURES.txt`.
- `run/`: the job script, guards and `demo.py`.
- `SHA256SUMS`: covers every file of the export. `README.md`, `tables.md` and `tables.py` were added after.
- Paths, host names and addresses are replaced with placeholders such as `<polystrata-checkout>`.
