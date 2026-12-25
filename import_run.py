"""Run on your machine with gh signed into your own repository."""

import argparse
import json
import pathlib
import subprocess
import httpx

p = argparse.ArgumentParser()
p.add_argument("repository", help="owner/name")
p.add_argument("run_id", type=int)
p.add_argument("--otlp", type=pathlib.Path)
p.add_argument("--diff", type=pathlib.Path)
args = p.parse_args()
log = subprocess.check_output(
    ["gh", "run", "view", str(args.run_id), "--repo", args.repository, "--log-failed"], encoding="utf8"
)
payload = {
    "job": f"{args.repository} #{args.run_id}",
    "log": log,
    "otlp": json.loads(args.otlp.read_text(encoding="utf8")) if args.otlp else {},
    "diff": args.diff.read_text(encoding="utf8") if args.diff else "",
}
r = httpx.post("http://127.0.0.1:8000/api/runs", json=payload, timeout=120)
r.raise_for_status()
print(r.json())
