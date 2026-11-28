"""
R1 runner. Usage (from R1/20_补充实验_API/engine_R1):

  python run_all.py --config ../FROZEN_CONFIG_R1/run_config.yaml --stage precheck
  python run_all.py --config ... --stage verify        # 2 calls (DeepSeek, Qwen), DEV item 1, four_d_full
  python run_all.py --config ... --stage pilot         # DEV-only pilot -> ../PILOT/
  python run_all.py --config ... --stage full          # experiments A-H, Q
  python run_all.py --config ... --stage complete      # completeness check + up to 3 re-run rounds

Resumable: every stage skips (item, condition, run, temperature) combinations
already completed in the experiment's checkpoint. Writes ../STATUS.json and,
on a hard stop, ../HALT_REPORT.md. API keys are read from env vars only.
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fourdpof.checkpoint_manager import CheckpointManager  # noqa: E402
from fourdpof.llm_client_dev import ProviderConfig, HardStop  # noqa: E402
from fourdpof.run_engine import RunContext, process_task  # noqa: E402
from r1 import plan as P  # noqa: E402
from r1.backup import backup_tree  # noqa: E402
from r1.cost import CostTracker, call_cost_cny  # noqa: E402
from r1.schedule import is_deepseek_peak, seconds_until_offpeak  # noqa: E402
from r1.stop_rules import StopMonitor, HALT  # noqa: E402

API_DIR = os.path.abspath(os.path.join(HERE, ".."))


def now_utc():
    return datetime.now(timezone.utc)


def log(msg, path=None):
    line = f"[{now_utc().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def provider_cfgs(cfg) -> dict:
    out = {}
    r = cfg["retry"]
    for name, p in cfg["providers"].items():
        out[name] = ProviderConfig(name=name, base_url=p["base_url"], model=p["model"], expected_model=p["expected_model"],
                                   api_key_env=p["api_key_env"], extra_body=p.get("extra_body") or {},
                                   timeout=p.get("timeout", 120), max_retries=r["max_retries"],
                                   backoff_base=r["backoff_base_seconds"], backoff_max=r["backoff_max_seconds"])
    return out


# ---------------------------------------------------------------- status
class Status:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.d = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}

    def update(self, **kw):
        with self.lock:
            self.d.update(kw)
            self.d["updated_utc"] = now_utc().isoformat(timespec="seconds")
            tmp = self.path + ".tmp"
            json.dump(self.d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
            os.replace(tmp, self.path)


# ---------------------------------------------------------------- precheck (stage 2)
def hf_logged_in() -> bool:
    if os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN"):
        return True
    if os.path.exists(os.path.expanduser("~/.cache/huggingface/token")):
        return True
    hf = shutil.which("hf") or os.path.expanduser("~/.local/bin/hf")
    if os.path.exists(hf):
        try:
            r = subprocess.run([hf, "auth", "whoami"], capture_output=True, text=True, timeout=60)
            return r.returncode == 0 and "not logged" not in (r.stdout + r.stderr).lower()
        except Exception:  # noqa: BLE001
            return False
    return False


def deepseek_balance(cfg):
    import requests
    key = os.environ.get(cfg["providers"]["deepseek"]["api_key_env"])
    r = requests.get(cfg["providers"]["deepseek"]["balance_url"], headers={"Authorization": f"Bearer {key}"}, timeout=30)
    return r.status_code, (r.json() if r.headers.get("content-type", "").startswith("application/json") else {})


def precheck(cfg) -> dict:
    res = {}
    for name, p in cfg["providers"].items():
        res[f"env_{p['api_key_env']}_present"] = bool(os.environ.get(p["api_key_env"]))
    res["huggingface_logged_in"] = hf_logged_in()
    free = shutil.disk_usage(API_DIR).free / 1e9
    res["disk_free_gb"] = round(free, 1)
    res["disk_ok"] = free >= 10
    res["deepseek_balance"] = "skipped (no key)"
    if res.get(f"env_{cfg['providers']['deepseek']['api_key_env']}_present"):
        try:
            code, body = deepseek_balance(cfg)
            infos = body.get("balance_infos") or []
            cny = [float(b["total_balance"]) for b in infos if b.get("currency") == "CNY"]
            res["deepseek_balance"] = {"http_status": code, "is_available": body.get("is_available"),
                                       "total_balance_cny": cny[0] if cny else None}
        except Exception as exc:  # noqa: BLE001
            res["deepseek_balance"] = f"error: {type(exc).__name__}"
    res["pass"] = all(v for k, v in res.items() if k.startswith("env_")) and res["huggingface_logged_in"] and res["disk_ok"]
    bal = res["deepseek_balance"]
    if isinstance(bal, dict):
        if bal.get("http_status") in (401, 402) or bal.get("is_available") is False:
            res["pass"] = False
            res["balance_problem"] = True
        elif bal.get("total_balance_cny") is not None and bal["total_balance_cny"] < cfg["budgets_cny"]["deepseek"]:
            res["balance_note"] = "balance below the DeepSeek budget cap; the run halts if the balance runs out (HTTP 402)"
    return res


# ---------------------------------------------------------------- engine plumbing
class Runner:
    def __init__(self, cfg, out_root, status: Status, logfile, ledger_name="cost_ledger.jsonl"):
        self.cfg = cfg
        self.out_root = out_root
        self.status = status
        self.logfile = logfile
        self.pcfg = provider_cfgs(cfg)
        self.halt = threading.Event()
        self.halt_reason = None
        self.ledger_path = os.path.join(out_root, ledger_name)
        spent = defaultdict(float)
        if os.path.exists(self.ledger_path):
            for line in open(self.ledger_path, encoding="utf-8"):
                d = json.loads(line)
                spent[d["provider"]] += d["cost_cny"]
        self.costs = CostTracker(cfg["budgets_cny"], dict(spent))
        sr = cfg["stop_rules"]
        self.monitors = {n: StopMonitor(n, p.expected_model, cfg["budgets_cny"][n], sr["parse_failure_window"],
                                        sr["parse_failure_threshold"], sr["consecutive_error_threshold"],
                                        cfg["retry"]["all_failing_minutes"] * 60) for n, p in self.pcfg.items()}
        self.ckpts = {}
        self.lock = threading.Lock()
        self.calls_done = Counter()
        self.calls_since_backup = 0
        self.rpm = defaultdict(deque)
        self.fingerprint_log = os.path.join(out_root, "fingerprint_changes.jsonl")

    def ckpt(self, exp_dir):
        with self.lock:
            if exp_dir not in self.ckpts:
                os.makedirs(exp_dir, exist_ok=True)
                self.ckpts[exp_dir] = CheckpointManager(os.path.join(exp_dir, "checkpoint.csv"))
            return self.ckpts[exp_dir]

    def exp_dir(self, t):
        x = t.experiment
        if x.startswith("PILOT_"):
            return os.path.join(self.out_root, x)
        return os.path.join(self.out_root, self.cfg["experiments"][x]["dir"])

    def on_call(self, rec, parse_ok, t):
        prov = t.provider
        cost = call_cost_cny(prov, rec.usage, self.cfg["prices_cny_per_million"],
                             datetime.fromisoformat(rec.request_sent_utc) if rec.request_sent_utc else now_utc(),
                             self.cfg.get("chinese_public_holidays", [])) if rec.ok else 0.0
        spent = self.costs.add(prov, cost)
        with self.lock:
            with open(self.ledger_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"provider": prov, "task": t.key, "sent": rec.request_sent_utc,
                                    "usage": rec.usage, "cost_cny": cost}, ensure_ascii=False) + "\n")
            self.calls_done[prov] += 1
            self.calls_since_backup += 1
        evs = self.monitors[prov].record(api_ok=rec.ok, response_model=rec.response_model,
                                         fingerprint=rec.system_fingerprint, parse_ok=parse_ok,
                                         spent_cny=spent, call_key=t.key, when_utc=rec.request_sent_utc or "")
        for e in evs:
            log(f"STOP-RULE {e.action} {e.rule}: {e.detail}", self.logfile)
            if e.rule == "fingerprint_change":
                with open(self.fingerprint_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"provider": prov, "detail": e.detail, "task": t.key}, ensure_ascii=False) + "\n")
            if e.action == HALT:
                raise HardStop(e.rule, e.detail)

    def rate_wait(self, prov):
        lim = self.cfg["providers"][prov].get("rpm_limit")
        if not lim:
            return
        while not self.halt.is_set():
            with self.lock:
                q = self.rpm[prov]
                t = time.time()
                while q and t - q[0] > 60:
                    q.popleft()
                if len(q) < lim:
                    q.append(t)
                    return
                wait = 60 - (t - q[0]) + 0.05
            time.sleep(max(0.05, wait))

    def peak_wait(self, prov):
        if not self.cfg["providers"][prov].get("respect_peak_hours"):
            return
        hol = self.cfg.get("chinese_public_holidays", [])
        while not self.halt.is_set() and is_deepseek_peak(now_utc(), hol):
            s = seconds_until_offpeak(now_utc(), hol)
            self.status.update(deepseek_paused_for_peak_until_utc=(now_utc().timestamp() + s))
            log(f"DeepSeek peak hours: pausing {int(s)} s", self.logfile)
            self.halt.wait(min(s + 5, 600))

    def run_tasks(self, tasks, label):
        """Run tasks with per-provider worker pools. Returns when done or halted."""
        by_prov = defaultdict(list)
        for t in tasks:
            by_prov[t.provider].append(t)
        threads = []
        for prov, ts in by_prov.items():
            q = queue.Queue()
            for t in ts:
                q.put(t)
            n = self.cfg["providers"][prov]["concurrency"]
            ctx_cache = {}

            def worker(prov=prov, q=q, ctx_cache=ctx_cache):
                while not self.halt.is_set():
                    try:
                        t = q.get_nowait()
                    except queue.Empty:
                        return
                    self.peak_wait(prov)
                    if self.halt.is_set():
                        return
                    self.rate_wait(prov)
                    d = self.exp_dir(t)
                    ctx = RunContext(provider_cfg=self.pcfg[prov], checkpoint=self.ckpt(d), exp_dir=d,
                                     cost_fn=lambda u, w, prov=prov: call_cost_cny(
                                         prov, u, self.cfg["prices_cny_per_million"], w,
                                         self.cfg.get("chinese_public_holidays", [])),
                                     on_call=self.on_call)
                    try:
                        process_task(t, ctx)
                    except HardStop as hs:
                        self.trigger_halt(hs.reason, hs.detail)
                        return
                    except Exception as exc:  # noqa: BLE001
                        log(f"UNEXPECTED {type(exc).__name__}: {exc} on {t.key}", self.logfile)
                    if self.monitors[prov].all_failing():
                        self.all_failing_protocol(prov)
                    if self.calls_since_backup >= self.cfg["output"]["backup_every_calls"]:
                        self.backup_all(f"{label}_every1000")

            for _ in range(n):
                th = threading.Thread(target=worker, daemon=True)
                th.start()
                threads.append(th)
        last = 0
        while any(th.is_alive() for th in threads):
            time.sleep(2)
            if time.time() - last > 60:
                last = time.time()
                self.status.update(calls_done=dict(self.calls_done), spent_cny={k: round(v, 4) for k, v in self.costs.spent.items()})
        self.status.update(calls_done=dict(self.calls_done), spent_cny={k: round(v, 4) for k, v in self.costs.spent.items()})

    def all_failing_protocol(self, prov):
        with self.lock:
            if getattr(self, "_af_running", False):
                return
            self._af_running = True
        log(f"{prov}: all requests failing for >= 30 min; waiting 30 min then retrying once (MASTER 5.6)", self.logfile)
        self.status.update(note=f"{prov} all-failing pause started {now_utc().isoformat()}")
        if self.halt.wait(1800):
            return
        m = self.monitors[prov]
        m.last_success_t = time.time() - m.all_fail_seconds + 600     # give the retry a 10-min window
        self._af_running = False

    def trigger_halt(self, reason, detail):
        if self.halt.is_set():
            return
        self.halt_reason = (reason, detail)
        self.halt.set()
        log(f"HARD STOP: {reason}: {detail}", self.logfile)

    def backup_all(self, label):
        with self.lock:
            self.calls_since_backup = 0
        dest = os.path.abspath(os.path.join(API_DIR, self.cfg["output"]["backup_dir"]))
        for d in sorted(set(self.ckpts)):
            r = backup_tree(d, dest, label)
            log(f"backup {os.path.basename(d)}: files={r['files']} copied={r['copied']} verified={r['verified']}", self.logfile)


def write_halt(reason, detail, stage):
    p = os.path.join(API_DIR, "HALT_REPORT.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(f"# HALT_REPORT\n\n- 时间（UTC）：{now_utc().isoformat(timespec='seconds')}\n- 阶段：{stage}\n"
                f"- 原因：{reason}\n- 详情：{detail}\n\n## 恢复方法\n\n"
                "排除原因后，在 `R1/20_补充实验_API/engine_R1` 下重新运行同一个 stage 的命令；"
                "已经完成的（条目, 条件, 运行编号, 温度）组合会自动跳过，不会重复调用。\n")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--stage", required=True, choices=["precheck", "verify", "pilot", "full", "complete"])
    ap.add_argument("--experiments", default=None, help="comma list, default all")
    a = ap.parse_args()
    os.chdir(API_DIR)
    cfg = P.load_cfg(os.path.relpath(os.path.join(HERE, a.config), API_DIR) if not os.path.isabs(a.config) else a.config)
    status = Status(os.path.join(API_DIR, "STATUS.json"))
    os.makedirs("logs", exist_ok=True)
    logfile = os.path.join("logs", f"run_{a.stage}.log")

    if a.stage == "precheck":
        r = precheck(cfg)
        status.update(precheck=r)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        if not r["pass"]:
            write_halt("precheck_failed", json.dumps(r, ensure_ascii=False), "2_precheck")
            sys.exit(2)
        return

    items = P.load_items(cfg)
    if a.stage == "verify":
        first_dev = sorted(i for i, d in items.items() if d["split"] == "dev")[0]
        from fourdpof.run_engine import Task
        dec = cfg["decoding"]
        tasks = [Task("VERIFY", prov, "four_d_full", items[first_dev], 0, dec["main_temperature"], dec["top_p"], dec["max_tokens"])
                 for prov in ("deepseek", "qwen")]
        runner = Runner(cfg, os.path.join(API_DIR, "VERIFY"), status, logfile)
        runner.exp_dir = lambda t: os.path.join(runner.out_root, t.provider)
        runner.run_tasks(tasks, "verify")
    elif a.stage == "pilot":
        runner = Runner(cfg, os.path.join(API_DIR, cfg["output"]["pilot_dir"]), status, logfile)
        tasks = P.order_tasks(P.pilot_tasks(cfg, items), cfg["seeds"]["send_order"])
        status.update(current_stage="4_pilot", pilot_tasks=len(tasks))
        runner.run_tasks(tasks, "pilot")
    else:
        exps = a.experiments.split(",") if a.experiments else list(cfg["experiments"])
        runner = Runner(cfg, API_DIR, status, logfile)
        rounds = 1 if a.stage == "full" else 3
        for rnd in range(rounds):
            tasks = P.order_tasks(P.all_tasks(cfg, items, exps), cfg["seeds"]["send_order"])
            todo = [t for t in tasks if not runner.ckpt(runner.exp_dir(t)).is_completed(t.item["item_id"], t.condition, t.run, t.temperature)]
            status.update(current_stage="6_full" if a.stage == "full" else f"7_rerun_round_{rnd+1}",
                          planned_tasks=len(tasks), remaining_tasks=len(todo))
            log(f"{a.stage} round {rnd+1}: {len(todo)} of {len(tasks)} tasks remaining", logfile)
            if not todo:
                break
            runner.run_tasks(todo, a.stage)
            if runner.halt.is_set():
                break
            runner.backup_all(f"{a.stage}_round{rnd+1}")
    if runner.halt.is_set():
        reason, detail = runner.halt_reason
        p = write_halt(reason, detail, a.stage)
        status.update(halted=True, halt_reason=reason, halt_detail=detail, halt_report=p)
        sys.exit(3)
    status.update(**{f"stage_{a.stage}_finished_utc": now_utc().isoformat(timespec="seconds")})


if __name__ == "__main__":
    main()
