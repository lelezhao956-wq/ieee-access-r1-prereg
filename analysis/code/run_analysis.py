"""Stage 8 orchestrator: runs every analysis module, records failures, writes ANALYSIS_RUN_LOG.json."""
import json, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import an_primary, an_ablation, an_calib, an_bands, an_compare, an_misc
from common import OUT, B

log = {"bootstrap_draws": B, "modules": {}}
only = sys.argv[1:] or ["an_primary", "an_ablation", "an_calib", "an_bands", "an_compare", "an_misc"]
for name in only:
    t = time.time()
    try:
        s = globals()[name].main()
        log["modules"][name] = {"ok": True, "seconds": round(time.time() - t, 1)}
    except Exception as e:
        log["modules"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-2500:]}
    print(name, log["modules"][name].get("ok"), log["modules"][name].get("error", ""), flush=True)
json.dump(log, open(os.path.join(OUT, "ANALYSIS_RUN_LOG.json"), "w"), indent=1, ensure_ascii=False)
