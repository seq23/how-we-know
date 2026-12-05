"""No lane calls Claude (owner via the coordinator, 2026-11-04).

The router answers from the model plan's $0 lanes (the shared free reader),
and when none of them answers it is a NAMED STOP - never the Claude CLI, never
a paid API, even with a Claude token in the environment. No workflow installs
the Claude CLI or hands a lane the Claude token. No network, no real CLI.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

LOOP = Path(__file__).resolve().parents[1]
ROOT = LOOP.parent
sys.path.insert(0, str(LOOP))
import llm_router as R  # noqa: E402

fails, examined = [], 0
cfg = json.loads(R.CONFIG.read_text())
examined += 1
if cfg.get("subscription_route"):
    fails.append("config/llm_routing.json still carries a subscription_route")

# With a Claude token in the environment and every free lane down, the route
# is a named stop, and the only process it starts is the shared free reader.
os.environ["CLAUDE_CODE_OAUTH_TOKEN"] = "sk-ant-oat01-TEST-must-never-be-used"
ran = []


def fake_run(argv, **kw):
    ran.append(list(argv))
    return subprocess.CompletedProcess(argv, 3, stdout='{"ok": false, "stop": "NO_FREE_MODEL", "reason": "TEST: every free lane down"}\n')


examined += 1
try:
    R.complete([{"role": "user", "content": "Say ok."}], "or-key", timeout=30, run=fake_run)
    fails.append("complete() answered with every free route down")
except R.LLMStop as e:
    if e.code != R.NO_FREE_MODEL:
        fails.append(f"the stop is not the named no-free-model stop: {e}")
examined += 1
if [a[:2] for a in ran] != [["node", str(R.READER)]] or any("claude" in " ".join(a) for a in ran):
    fails.append(f"complete() started something other than the free reader: {ran}")

for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
    examined += 1
    text = wf.read_text()
    for bad in ("@anthropic-ai/claude-code", "CLAUDE_CODE_OAUTH_TOKEN", "claude -p"):
        if bad in text:
            fails.append(f"{wf.name} still carries {bad!r}")

for f in fails:
    print("FAIL:", f)
print(f"no-claude route: {examined} check(s), {len(fails)} failure(s)")
sys.exit(1 if fails or examined < 4 else 0)
