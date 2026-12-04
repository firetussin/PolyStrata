# D: extended-context fresh prompts with strata_bench's own run_prompt (poly.6 copy, same as <host>'s earlier runs).
# STEPS env: "tokens:label:runs,..."; /metrics totals recorded before/after each step (contention check).
import sys, os, json, urllib.request
sys.path.insert(0, os.environ["BENCH_TOOLS"])
import strata_bench as B
B.render_readme = lambda res: "# <host> extended-context run (D): see results.json; README of the quick check does not apply\n"
def metrics():
    r = urllib.request.Request("http://127.0.0.1:8080/metrics", headers={"Authorization": "Bearer " + os.environ["STRATA_KEY"]})
    try: return json.load(urllib.request.urlopen(r, timeout=10)).get("totals", {})
    except Exception as e: return {"error": str(e)}
def run(self):
    log = []
    for s in os.environ["STEPS"].split(","):
        t, label, n = s.split(":"); self.runs = int(n)
        if label.startswith("fill"): self.ctx = None   # near-max fill: let the server judge the size (400 if over)
        before = metrics(); self.run_prompt(int(t), label); after = metrics()
        log.append({"label": label, "tokens": int(t), "runs": int(n), "metrics_before": before, "metrics_after": after})
        json.dump(log, open(os.environ["OUT_DIR"] + "/contention-log.json", "w"), indent=1)
    return self.out
B.Suite.run = run
sys.exit(B.main())
