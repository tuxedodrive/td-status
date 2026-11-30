"""The one place eval tests learn how today's system (Upptime) is laid out.

Every eval test reads the system through this module. A regrown status service
replaces this file with its own adapter that answers the same questions; the
eval tests and docs/evals/ stay as they are. Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CONFIG = ROOT / ".upptimerc.yml"
WORKFLOWS = ROOT / ".github" / "workflows"
PUBLISHED_REF = os.environ.get("TD_STATUS_PUBLISHED_REF", "origin/gh-pages")


# --- a small YAML reader, enough for .upptimerc.yml (mappings, lists, scalars, | blocks) ---

def _scalar(text: str):
    text = text.strip()
    if text.startswith(("'", '"')) and text.endswith(text[0]) and len(text) > 1:
        return text[1:-1]
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if text in ("true", "false"):
        return text == "true"
    return text


def _strip_comment(line: str) -> str:
    out, quote = [], None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def parse_yaml(text: str):
    raw = text.splitlines()
    lines: list[tuple[int, str]] = []
    i = 0
    while i < len(raw):
        line = raw[i]
        stripped = _strip_comment(line)
        if stripped.strip():
            indent = len(stripped) - len(stripped.lstrip())
            body = stripped.strip()
            if body.endswith(": |") or body == "- |":
                block, j = [], i + 1
                while j < len(raw) and (not raw[j].strip() or len(raw[j]) - len(raw[j].lstrip()) > indent):
                    block.append(raw[j])
                    j += 1
                inner = min((len(b) - len(b.lstrip()) for b in block if b.strip()), default=0)
                value = "\n".join(b[inner:] for b in block).rstrip("\n") + "\n"
                lines.append((indent, body[:-1].rstrip() + " " + json.dumps(value)))
                i = j
                continue
            lines.append((indent, body))
        i += 1

    def parse_block(pos: int, indent: int):
        if lines[pos][1].startswith("- "):
            items = []
            while pos < len(lines) and lines[pos][0] == indent and lines[pos][1].startswith("- "):
                rest = lines[pos][1][2:]
                if re.match(r"^[^\s:]+:( |$)", rest) and not rest.startswith(("'", '"')):
                    lines[pos] = (indent + 2, rest)
                    value, pos = parse_block(pos, indent + 2)
                else:
                    value, pos = _value(rest), pos + 1
                items.append(value)
            return items, pos
        mapping = {}
        while pos < len(lines) and lines[pos][0] == indent and not lines[pos][1].startswith("- "):
            key, _, rest = lines[pos][1].partition(":")
            key = _scalar(key)
            rest = rest.strip()
            pos += 1
            if rest:
                mapping[key] = _value(rest)
            elif pos < len(lines) and lines[pos][0] > indent:
                mapping[key], pos = parse_block(pos, lines[pos][0])
            elif pos < len(lines) and lines[pos][0] == indent and lines[pos][1].startswith("- "):
                mapping[key], pos = parse_block(pos, indent)
            else:
                mapping[key] = None
        return mapping, pos

    def _value(rest: str):
        if rest.startswith('"') and rest.endswith('"'):
            try:
                return json.loads(rest)
            except json.JSONDecodeError:
                return rest[1:-1]
        return _scalar(rest)

    return parse_block(0, 0)[0] if lines else {}


def config() -> dict:
    return parse_yaml(CONFIG.read_text(encoding="utf-8"))


# --- questions the eval tests ask of the system ---

def registry() -> list[dict]:
    """Configured checks, in order."""
    return config()["sites"]


def check_schedule() -> tuple[str, str]:
    """(declared check cron, cron of the workflow that runs checks)."""
    workflow = (WORKFLOWS / "upptime-checks.yml").read_text(encoding="utf-8")
    match = re.search(r'^\s+- cron:\s+"([^"]+)"', workflow, re.M)
    return config()["workflowSchedule"]["checks"], match.group(1) if match else ""


def engine_versions() -> set[str]:
    """Versions of the probing engine the probe workflows pin."""
    found = set()
    for name in ("upptime-checks.yml", "uptime.yml"):
        found |= set(re.findall(r"upptime/uptime-monitor@(v[\d.]+)", (WORKFLOWS / name).read_text(encoding="utf-8")))
    return found


def newest_result_ms() -> int:
    """When the newest committed check result was written, in epoch milliseconds."""
    from datetime import datetime
    stamps = [r["lastUpdated"] for r in history_records().values()]
    return int(max(datetime.fromisoformat(s.replace("Z", "+00:00")) for s in stamps).timestamp() * 1000)


def summary() -> list[dict]:
    return json.loads((ROOT / "history" / "summary.json").read_text(encoding="utf-8"))


def history_records() -> dict[str, dict]:
    records = {}
    for path in sorted((ROOT / "history").glob("*.yml")):
        records[path.stem] = parse_yaml(path.read_text(encoding="utf-8"))
    return records


def badge_files() -> dict[str, dict]:
    out = {}
    for path in sorted((ROOT / "api").glob("*/*.json")):
        out[f"{path.parent.name}/{path.name}"] = json.loads(path.read_text(encoding="utf-8"))
    return out


def artifact_slugs() -> dict[str, set[str]]:
    return {
        "history": {p.stem for p in (ROOT / "history").glob("*.yml")},
        "api": {p.name for p in (ROOT / "api").iterdir() if p.is_dir()},
        "graphs": {p.name for p in (ROOT / "graphs").iterdir() if p.is_dir()},
    }


def published_bytes(path: str) -> bytes:
    """A file from the published site (the gh-pages branch)."""
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{PUBLISHED_REF}:{path}"],
                          capture_output=True, check=True).stdout


def published_file(path: str) -> str:
    return published_bytes(path).decode("utf-8")


def site_hosts() -> set[str]:
    return {
        (ROOT / "CNAME").read_text(encoding="utf-8").strip(),
        config()["status-website"]["cname"],
        published_file("CNAME").strip(),
    }


def alert_issues() -> list[dict]:
    """Status issues the running system opened, frozen from GitHub; the fixture names its producer."""
    return json.loads((FIXTURES / "alert-issues.json").read_text(encoding="utf-8"))["issues"]


# --- the published page in a real browser, loopback only ---

def chrome() -> str | None:
    for candidate in (os.environ.get("TD_STATUS_CHROME"),
                      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                      shutil.which("google-chrome"), shutil.which("chromium")):
        if candidate and Path(candidate).exists():
            return candidate
    return None


def render_page(open_status_issues: list[dict], down_slugs: set[str] = frozenset(), width: int = 820, height: int = 1180,
                clock_ms: int | None = None) -> dict:
    """Render the published page against committed data, on 127.0.0.1 only.

    down_slugs marks those checks down in a synthetic copy of summary.json;
    open_status_issues is what the page's GitHub issues query returns;
    clock_ms, when given, is what the page's Date.now() reads at load.
    """
    from page_harness import render  # local import: only browser tests need it
    model = summary()
    for entry in model:
        if entry["slug"] in down_slugs:
            entry["status"] = "down"
    return render(chrome(), published_bytes, model, open_status_issues, width, height, clock_ms)
