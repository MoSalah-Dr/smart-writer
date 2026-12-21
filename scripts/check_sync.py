#!/usr/bin/env python3
"""Verify sync between the gemini-antigravity branch and main, and optionally install locally.

Usage:
    python scripts/check_sync.py            # audit branch sync, shared files, manifests & hooks
    python scripts/check_sync.py --install  # also copy plugin files to ~/.gemini/config/plugins/smart-writer-for-gemini
"""

import argparse
import json
import os
import py_compile
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Files that exist ONLY on main (Claude Code) and must remain absent on gemini-antigravity.
CLAUDE_ONLY = {
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "commands/new-paper.md",
    "hooks/hooks.json",
}

# Files that exist ONLY on gemini-antigravity (Antigravity + Gemini native).
GEMINI_ONLY = {
    "plugin.json",
    "hooks.json",
    "rules/AGENTS.md",
    "skills/humanizer/SKILL.md",
    "skills/new-paper/SKILL.md",
    "scripts/check_sync.py",
}

# Files intentionally adapted between main and gemini-antigravity (review manually on release).
ADAPTED_FILES = {
    "README.md",
    "THIRD_PARTY_NOTICES.md",
    "agents/writer.md",
    "agents/citation-finder.md",
    "agents/citation-verifier.md",
    "agents/reviewer.md",
    "agents/abbreviation-checker.md",
    "hooks/pipeline_hook.py",
    "skills/citations/SKILL.md",
    "skills/academic-writing/references/Papers Examples/README.md",
}

# Allowed top-level fields in Antigravity plugin.json.
ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

# Top-level items copied into ~/.gemini/config/plugins/smart-writer-for-gemini/.
INSTALL_ITEMS = (
    "plugin.json",
    "hooks.json",
    "README.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "assets",
    "agents",
    "hooks",
    "rules",
    "skills",
)


def git(*args):
    proc = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def check_sync(base_ref):
    problems = []

    # 1. Ancestor / unmerged commits check
    rc, unmerged, _ = git("log", "--oneline", f"HEAD..{base_ref}")
    if rc != 0:
        problems.append(f"Could not inspect git history against {base_ref}.")
    elif unmerged:
        print(f"[WARN] Commits on {base_ref} not yet merged into HEAD:")
        for line in unmerged.splitlines():
            print(f"  - {line}")
        problems.append(f"{len(unmerged.splitlines())} unmerged commit(s) on {base_ref}.")
    else:
        print(f"[OK] All commits on {base_ref} are merged into HEAD.")

    # 2. Version alignment against main:.claude-plugin/plugin.json
    plugin_json_path = REPO_ROOT / "plugin.json"
    plugin_meta = json.loads(plugin_json_path.read_text(encoding="utf-8"))
    unknown_keys = set(plugin_meta.keys()) - ALLOWED_PLUGIN_KEYS
    if unknown_keys:
        problems.append(f"plugin.json has unsupported Antigravity keys: {sorted(unknown_keys)}")
    else:
        print(f"[OK] plugin.json valid ({plugin_meta.get('name')} v{plugin_meta.get('version')}).")

    rc, main_manifest_raw, _ = git("show", f"{base_ref}:.claude-plugin/plugin.json")
    if rc == 0 and main_manifest_raw:
        main_ver = json.loads(main_manifest_raw).get("version", "")
        gem_ver = str(plugin_meta.get("version", ""))
        gem_base = gem_ver.split("-")[0]
        if main_ver and gem_base != main_ver:
            problems.append(
                f"Version mismatch: {base_ref} is {main_ver}, plugin.json base is {gem_base} ({gem_ver})."
            )
        else:
            print(f"[OK] Base version matches {base_ref} ({main_ver}).")

    # 3. Validate root hooks.json & compile Python files
    hooks_json = json.loads((REPO_ROOT / "hooks.json").read_text(encoding="utf-8"))
    if not isinstance(hooks_json, dict) or not hooks_json:
        problems.append("hooks.json is empty or not a JSON object.")
    else:
        print(f"[OK] hooks.json valid ({len(hooks_json)} named hook entries).")

    py_files = [REPO_ROOT / "hooks" / "pipeline_hook.py"] + sorted(
        REPO_ROOT.glob("skills/**/scripts/*.py")
    )
    for pyf in py_files:
        py_compile.compile(str(pyf), doraise=True)
    print(f"[OK] Compiled {len(py_files)} Python files cleanly.")

    # 4. File-level diff classification against base_ref
    rc, diff_out, _ = git("diff", "--name-status", base_ref)
    unexpected_shared = []
    adapted_changed = []
    if rc == 0 and diff_out:
        for line in diff_out.splitlines():
            parts = line.split("\t", 1)
            if len(parts) != 2:
                continue
            status, rel = parts[0], parts[1].strip('"')
            if rel in CLAUDE_ONLY or rel in GEMINI_ONLY:
                continue
            if rel in ADAPTED_FILES:
                adapted_changed.append((status, rel))
            else:
                unexpected_shared.append((status, rel))

    # Ensure Claude-only files did not sneak back in during a merge
    reintroduced = [p for p in CLAUDE_ONLY if (REPO_ROOT / p).exists()]
    if reintroduced:
        problems.append(f"Claude-only files present on gemini-antigravity: {reintroduced}")

    if unexpected_shared:
        print(f"[WARN] Shared files differ from {base_ref} (expected identical):")
        for st, rel in unexpected_shared:
            print(f"  {st}\t{rel}")
        problems.append(f"{len(unexpected_shared)} shared file(s) drifted from {base_ref}.")
    else:
        print(f"[OK] All shared skills, references, CSL styles, and scripts match {base_ref}.")

    if adapted_changed:
        print(f"[INFO] Platform-adapted files ({len(adapted_changed)}):")
        for st, rel in adapted_changed:
            print(f"  {st}\t{rel}")

    # 5. Guard against stray ${CLAUDE_PLUGIN_ROOT} in active plugin files
    stale = []
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for fname in files:
            if fname in ("CHANGELOG.md", "README.md", "check_sync.py") or fname.endswith(".pyc"):
                continue
            fpath = Path(root) / fname
            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if "CLAUDE_PLUGIN_ROOT" in text:
                stale.append(str(fpath.relative_to(REPO_ROOT)))
    if stale:
        problems.append(f"Found stale CLAUDE_PLUGIN_ROOT references in: {stale}")
    else:
        print("[OK] Zero stale CLAUDE_PLUGIN_ROOT placeholders.")

    return problems


def install_local():
    plugin_meta = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
    plugin_name = plugin_meta["name"]
    dst = Path.home() / ".gemini" / "config" / "plugins" / plugin_name
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for item in INSTALL_ITEMS:
        src = REPO_ROOT / item
        target = dst / item
        if src.is_dir():
            shutil.copytree(src, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        elif src.is_file():
            shutil.copy2(src, target)
    print(f"[OK] Installed {plugin_name} v{plugin_meta.get('version')} to {dst}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="main", help="Base branch to compare against (default: main)")
    parser.add_argument("--install", action="store_true", help="Install plugin into ~/.gemini/config/plugins/")
    args = parser.parse_args()

    problems = check_sync(args.base)
    if args.install:
        install_local()

    if problems:
        print("\nSync issues found:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nAll sync checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
