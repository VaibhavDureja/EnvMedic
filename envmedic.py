"""Read-only, local project diagnostics. No commands are executed."""
import argparse
import json
import os
import re
import shutil
from pathlib import Path

KEY = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")
LIMIT = 1024 * 1024


def read_keys(path):
    if path.is_symlink() or not path.is_file():
        return None
    try:
        with path.open("rb") as f:
            data = f.read(LIMIT + 1)
        if len(data) > LIMIT:
            return None
        return {m.group(1) for line in data.decode("utf-8-sig").splitlines()
                if (m := KEY.match(line))}
    except (OSError, UnicodeError):
        return None


def diagnose(root, environ=None, which=None, show_keys=False):
    root = Path(root)
    environ = os.environ if environ is None else environ
    which = shutil.which if which is None else which
    results = []

    def add(status, check, detail):
        results.append(dict(status=status, check=check, detail=detail))

    def exists(name):
        return (root / name).exists()

    python = any(exists(n) for n in ("pyproject.toml", "requirements.txt", "Pipfile"))
    node = exists("package.json")
    for tool in ["git"] + (["python"] if python else []) + (["node", "npm"] if node else []):
        found = which(tool) or (tool == "python" and which("python3"))
        add("ok" if found else "warn", "tool:" + tool,
            "available on PATH" if found else "not found on PATH")
    if not python and not node:
        add("info", "project", "No supported Python or Node project manifest found")
    if node:
        locks = [n for n in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb") if exists(n)]
        add("warn" if len(locks) != 1 else "ok", "node:lockfile",
            "multiple lockfiles found" if len(locks) > 1 else "no lockfile found" if not locks else "one lockfile found")
        add("info", "node:dependencies", "node_modules exists; installation not verified" if exists("node_modules") else "node_modules absent; dependencies may use another layout")
    if python:
        add("info", "python:venv", "local .venv exists" if exists(".venv") else "no local .venv found; other environments may be valid")
    template = next((root / n for n in (".env.example", ".env.sample", ".env.template") if exists(n)), None)
    if template is None:
        add("info", "env:template", "no supported environment template found")
    else:
        expected = read_keys(template)
        actual = read_keys(root / ".env") if exists(".env") else set()
        if expected is None or actual is None:
            add("warn", "env:keys", "template or .env could not be safely read")
        else:
            missing = sorted(expected - actual - set(environ))
            detail = f"{len(missing)} expected key(s) absent from .env and process environment"
            if show_keys and missing:
                detail += ": " + ", ".join(missing)
            add("warn" if missing else "ok", "env:keys", detail)
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check"], nargs="?", default="check")
    parser.add_argument("--path", default=".", help="project directory")
    parser.add_argument("--json", action="store_true", help="structured report")
    parser.add_argument("--show-keys", action="store_true", help="include missing variable names (not values)")
    parser.add_argument("--strict", action="store_true", help="exit 1 for warnings")
    args = parser.parse_args(argv)
    if not Path(args.path).is_dir():
        parser.error("project directory does not exist")
    results = diagnose(args.path, show_keys=args.show_keys)
    if args.json:
        print(json.dumps({"schema_version": 1, "checks": results}, indent=2))
    else:
        for item in results:
            print(f"[{item['status'].upper()}] {item['check']}: {item['detail']}")
    return int(args.strict and any(x["status"] == "warn" for x in results))


if __name__ == "__main__":
    raise SystemExit(main())
