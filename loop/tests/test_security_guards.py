"""Regression guards for security alerts (Dependabot + CodeQL) in how-we-know.

Guards:
  1. requirements-loop.txt pins Pillow >= 13.0.0.
  2. site/package-lock.json pins sharp >= 0.35.5 and undici >= 7.30.1.
  3. bootstrap_youtube_oauth.write_owner_only_json writes 0600 files and
     bootstrap_youtube_oauth.py does not write client_secret to the token file.
  4. site/scripts/search-console-truth.mjs never interpolates creds.client_email
     into namedStop().
  5. loop/tests/test_breaker.py and test_cadence_policy.py never call
     deprecated tempfile.mktemp().
  6. loop/upload.py credential_stop() returns allowlisted stop strings and
     never reflects arbitrary credential-dict values into output.

Hard-fails if it examines zero items.
"""
from __future__ import annotations

import importlib.util
import json
import re
import stat
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOOP = HERE.parent
ROOT = LOOP.parent
sys.path.insert(0, str(LOOP))
sys.path.insert(0, str(ROOT / "auth"))

import upload as up  # noqa: E402


def _ver_tuple(ver: str) -> tuple[int, ...]:
    return tuple(int(p) for p in re.findall(r"\d+", ver)[:3])


def check() -> list[str]:
    fails: list[str] = []
    examined = 0

    # 1. Pillow >= 13.0.0 in requirements-loop.txt
    req_text = (ROOT / "requirements-loop.txt").read_text(encoding="utf-8")
    pillow_pins = re.findall(r"(?im)^pillow\s*(?:==|>=)\s*([0-9.]+)", req_text)
    examined += 1
    if not pillow_pins:
        fails.append("requirements-loop.txt has zero pillow version pins")
    for ver in pillow_pins:
        examined += 1
        if _ver_tuple(ver) < (13, 0, 0):
            fails.append(f"requirements-loop.txt pins vulnerable pillow {ver} (< 13.0.0)")

    # 2. site/package-lock.json sharp >= 0.35.5 and undici >= 7.30.1
    lock = json.loads((ROOT / "site" / "package-lock.json").read_text(encoding="utf-8"))
    pkgs = lock.get("packages") or {}
    for name, floor in (("sharp", (0, 35, 5)), ("undici", (7, 30, 1))):
        matches = [
            (k, v.get("version", ""))
            for k, v in pkgs.items()
            if k.endswith(f"/{name}") and v.get("version")
        ]
        examined += 1
        if not matches:
            fails.append(f"site/package-lock.json resolved zero entries for {name}")
        for key, ver in matches:
            examined += 1
            if _ver_tuple(ver) < floor:
                fails.append(
                    f"site/package-lock.json {key} is {ver}, below fixed floor {'.'.join(map(str, floor))}"
                )

    # 3. bootstrap_youtube_oauth.py owner-only write and no client_secret duplication
    boot_path = ROOT / "site" / "production" / "automation" / "bootstrap_youtube_oauth.py"
    boot_src = boot_path.read_text(encoding="utf-8")
    examined += 1
    if "'client_secret':" in boot_src or '"client_secret":' in boot_src:
        fails.append("bootstrap_youtube_oauth.py still writes client_secret into the token file")
    spec = importlib.util.spec_from_file_location("bootstrap_youtube_oauth", boot_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory(prefix="boot-sec-") as td:
        out = Path(td) / "tok.json"
        mod.write_owner_only_json(out, {"ok": True})
        mode = stat.S_IMODE(out.stat().st_mode)
        examined += 1
        if mode != 0o600:
            fails.append(f"write_owner_only_json wrote mode {oct(mode)}, expected 0o600")

    # 4. search-console-truth.mjs never interpolates creds.client_email
    gsc_src = (ROOT / "site" / "scripts" / "search-console-truth.mjs").read_text(encoding="utf-8")
    examined += 1
    if "${creds.client_email}" in gsc_src:
        fails.append("search-console-truth.mjs still logs creds.client_email from GSC_SERVICE_ACCOUNT_JSON")

    # 5. No tempfile.mktemp in loop tests
    for rel in ("loop/tests/test_breaker.py", "loop/tests/test_cadence_policy.py"):
        examined += 1
        if "tempfile.mktemp" in (ROOT / rel).read_text(encoding="utf-8"):
            fails.append(f"{rel} still calls deprecated tempfile.mktemp()")

    # 6. credential_stop never reflects arbitrary tainted dict values
    sentinel = "UNEXPECTED-RAW-CRED-VALUE"
    cfg = {"credentials": {"youtube_oauth_client_env": "YT_CLIENT", "youtube_oauth_refresh_env": "YT_REFRESH"}}
    code, msg, unblock = up.credential_stop({"unusable": sentinel}, cfg)
    examined += 1
    if sentinel in code or sentinel in msg or sentinel in unblock:
        fails.append("upload.credential_stop reflected arbitrary value from creds dict")
    if code != "OAUTH_UNUSABLE":
        fails.append(f"upload.credential_stop returned {code!r} for unknown state, expected OAUTH_UNUSABLE")

    if examined == 0:
        fails.append("examined ZERO security guards")
    print(f"inspected {examined} security guard check(s)")
    return fails


if __name__ == "__main__":
    failures = check()
    for item in failures:
        print(f"  x {item}")
    print("all green - security guards passed" if not failures else f"{len(failures)} failure(s)")
    sys.exit(1 if failures else 0)
