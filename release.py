#!/usr/bin/env python3
"""Release automation script for NIBE Smart Debugger & Optimizer.

Bumps manifest.json, package.json & frontend card versions, performs
security/credential checks, runs Python & frontend test suites, builds the
Lovelace card bundle, commits, tags, pushes, and creates a GitHub release via gh CLI.

Supports --dry-run mode to validate security and preview actions without making changes.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).parent.resolve()
DOMAIN = "nibe_debug"
MANIFEST_PATH = ROOT_DIR / "custom_components" / DOMAIN / "manifest.json"
PACKAGE_JSON_PATH = ROOT_DIR / "package.json"
FRONTEND_CONSTANTS_PATH = ROOT_DIR / "frontend" / "src" / "constants.js"
JS_PATH = ROOT_DIR / "custom_components" / DOMAIN / "frontend" / "nibe-debug-card.js"

# Security check regexes
SUSPICIOUS_PATTERNS = [
    (re.compile(r"gh[opsu]_[A-Za-z0-9_]{36,255}"), "GitHub Token"),
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "Private Key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS Access Key"),
    (
        re.compile(
            r"""(?i)(api[_-]?key|secret[_-]?key|auth[_-]?token|ha[_-]?token)\s*[:=]\s*['\"][A-Za-z0-9_\-\.]{20,}['\"]"""
        ),
        "Generic Secret/Token",
    ),
    (re.compile(r"eyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}"), "JWT / HA Long-Lived Token"),
    (re.compile(r"https?://192\.168\.\d+\.\d+"), "Local LAN IP URL"),
]

IGNORED_SCAN_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules"}
IGNORED_SCAN_FILES = {"release.py", "package-lock.json"}


def check_for_credentials() -> bool:
    """Scan the repository for potential secrets, tokens, private keys, or LAN IPs."""
    print("Scanning repository for accidental credentials or secrets...")
    found_issues = []

    for path in ROOT_DIR.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_SCAN_DIRS for part in path.parts):
            continue
        if path.name in IGNORED_SCAN_FILES:
            continue

        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pattern, desc in SUSPICIOUS_PATTERNS:
                matches = pattern.findall(content)
                if matches:
                    rel_path = path.relative_to(ROOT_DIR)
                    sample = matches[0] if isinstance(matches[0], str) else str(matches[0])
                    found_issues.append(f"  - [{desc}] in {rel_path}: {sample[:12]}***")
        except Exception as exc:  # pylint: disable=broad-except
            print(f"Warning: Could not scan {path}: {exc}")

    if found_issues:
        print("\nSECURITY CHECK FAILED! Potential credentials/keys detected:")
        for issue in found_issues:
            print(issue)
        print("\nPlease remove any credentials before making a release.")
        return False

    print("Security scan passed! No credentials or secrets found.")
    return True


def determine_version(requested_version: str | None, current_version: str) -> str:
    """Determine target version from argument or by bumping patch version."""
    if requested_version:
        return requested_version.lstrip("v")

    parts = current_version.split(".")
    if len(parts) >= 3 and parts[-1].isdigit():
        parts[-1] = str(int(parts[-1]) + 1)
        return ".".join(parts)

    raise ValueError(f"Cannot auto-bump current version '{current_version}'. Please specify manually.")


def run_tests() -> bool:
    """Run pytest test suite and frontend test suite."""
    print("\nRunning tests prior to release...")

    if shutil.which("npm"):
        print("  Running npm test (frontend test runner)...")
        try:
            subprocess.run(["npm", "test"], cwd=ROOT_DIR, check=True)
            print("  Frontend tests passed!")
        except subprocess.CalledProcessError:
            print("  Frontend tests failed!")
            return False
    else:
        print("  npm not found, skipping frontend tests.")

    pytest_bin: Path | str | None = ROOT_DIR / ".venv" / "bin" / "pytest"
    if not Path(pytest_bin).exists():
        pytest_bin = shutil.which("pytest")

    if pytest_bin:
        print("  Running pytest...")
        try:
            subprocess.run([str(pytest_bin), "-v"], cwd=ROOT_DIR, check=True)
            print("  Python tests passed!")
        except subprocess.CalledProcessError:
            print("  Python tests failed!")
            return False
    else:
        print("  pytest not found, skipping Python tests.")

    return True


def build_frontend_bundle() -> bool:
    """Build the frontend bundle into custom_components/.../nibe-debug-card.js."""
    if not shutil.which("npm"):
        print("  npm not found, skipping frontend bundle build.")
        return True

    print("Building frontend bundle (npm run build)...")
    try:
        subprocess.run(["npm", "run", "build"], cwd=ROOT_DIR, check=True)
        print("  Frontend bundle built successfully!")
        return True
    except subprocess.CalledProcessError as exc:
        print(f"  Frontend build failed: {exc}")
        return False


def run_dry_run(target_version: str, current_version: str) -> None:
    """Execute dry-run validation without modifying files or git."""
    print("\n--- DRY RUN VALIDATION ---")
    print(f"Current version : {current_version}")
    print(f"Target version  : {target_version}")
    print(f"Manifest file   : {MANIFEST_PATH.relative_to(ROOT_DIR)} (exists: {MANIFEST_PATH.exists()})")
    print(f"Package file    : {PACKAGE_JSON_PATH.relative_to(ROOT_DIR)} (exists: {PACKAGE_JSON_PATH.exists()})")
    print(f"Frontend consts : {FRONTEND_CONSTANTS_PATH.relative_to(ROOT_DIR)} (exists: {FRONTEND_CONSTANTS_PATH.exists()})")
    print(f"Card bundle JS  : {JS_PATH.relative_to(ROOT_DIR)} (exists: {JS_PATH.exists()})")

    git_status = subprocess.run(
        ["git", "status", "--short"], cwd=ROOT_DIR, capture_output=True, text=True, check=True
    ).stdout.strip()
    if git_status:
        print("\nUncommitted changes that would be included:")
        for line in git_status.splitlines():
            print(f"  {line}")
    else:
        print("\nWorking tree is clean.")

    npm_path = shutil.which("npm")
    print(f"\nNode.js / npm   : {'Found at ' + npm_path if npm_path else 'Not found'}")

    env = os.environ.copy()
    env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"
    gh_path = shutil.which("gh", path=env["PATH"])
    print(f"GitHub CLI (gh) : {'Found at ' + gh_path if gh_path else 'Not found (manual release needed)'}")

    print("\nActions that would be taken in real run:")
    print("  1. Run Python & Frontend test suites")
    print(f"  2. Update {MANIFEST_PATH.name} version -> {target_version}")
    print(f"  3. Update {PACKAGE_JSON_PATH.name} version -> {target_version}")
    print(f"  4. Update {FRONTEND_CONSTANTS_PATH.name} CARD_VERSION -> {target_version}")
    print(f"  5. Build frontend bundle (npm run build) -> {JS_PATH.name}")
    print(f"  6. git add . && git commit -m 'chore: release v{target_version}'")
    print("  7. git push origin main")
    print(f"  8. git tag v{target_version} && git push origin v{target_version}")
    print(f"  9. gh release create v{target_version} --generate-notes")
    print("\nDRY RUN SUCCESSFUL: All checks and validations passed!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Release automation for NIBE Smart Debugger & Optimizer")
    parser.add_argument("version", nargs="?", default=None, help="Target version (e.g. 0.1.0)")
    parser.add_argument("--dry-run", action="store_true", help="Preview release actions without modifying anything")
    parser.add_argument("--skip-tests", action="store_true", help="Skip running tests before release")
    args = parser.parse_args()

    if not check_for_credentials():
        sys.exit(1)

    if not MANIFEST_PATH.exists():
        print(f"Error: {MANIFEST_PATH} does not exist.")
        sys.exit(1)

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    current_version = manifest.get("version", "0.0.0")

    try:
        version = determine_version(args.version, current_version)
    except ValueError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    if args.dry_run:
        run_dry_run(version, current_version)
        return

    if not args.skip_tests:
        if not run_tests():
            print("\nRelease aborted due to test failures.")
            sys.exit(1)

    print(f"Bumping version from {current_version} to {version}...")

    manifest["version"] = version
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print(f"Updated {MANIFEST_PATH.name} to version {version}")

    if PACKAGE_JSON_PATH.exists():
        with open(PACKAGE_JSON_PATH, "r", encoding="utf-8") as f:
            pkg = json.load(f)
        pkg["version"] = version
        with open(PACKAGE_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(pkg, f, indent=2)
            f.write("\n")
        print(f"Updated {PACKAGE_JSON_PATH.name} to version {version}")

    if FRONTEND_CONSTANTS_PATH.exists():
        with open(FRONTEND_CONSTANTS_PATH, "r", encoding="utf-8") as f:
            const_content = f.read()
        const_content = re.sub(
            r'export const CARD_VERSION = ".*?";',
            f'export const CARD_VERSION = "{version}";',
            const_content,
        )
        with open(FRONTEND_CONSTANTS_PATH, "w", encoding="utf-8") as f:
            f.write(const_content)
        print(f"Updated {FRONTEND_CONSTANTS_PATH.name} to version {version}")

    if not build_frontend_bundle():
        print("\nRelease aborted due to frontend bundle build failure.")
        sys.exit(1)

    if JS_PATH.exists():
        with open(JS_PATH, "r", encoding="utf-8") as f:
            js_content = f.read()
        js_content = re.sub(
            r'const CARD_VERSION = ".*?";',
            f'const CARD_VERSION = "{version}";',
            js_content,
        )
        with open(JS_PATH, "w", encoding="utf-8") as f:
            f.write(js_content)

    print("Files updated and bundle built successfully. Proceeding with Git commit and push...")

    try:
        subprocess.run(["git", "add", "."], cwd=ROOT_DIR, check=True)
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=ROOT_DIR, capture_output=True, text=True, check=True
        )
        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", f"chore: release v{version}"], cwd=ROOT_DIR, check=True)
            subprocess.run(["git", "push", "origin", "main"], cwd=ROOT_DIR, check=True)
        else:
            print("Working tree clean, skipping commit.")
    except subprocess.CalledProcessError as exc:
        print(f"Failed to commit/push to main: {exc}")
        sys.exit(1)

    print(f"Tagging release v{version}...")
    try:
        subprocess.run(["git", "tag", f"v{version}"], cwd=ROOT_DIR, check=True)
        subprocess.run(["git", "push", "origin", f"v{version}"], cwd=ROOT_DIR, check=True)
    except subprocess.CalledProcessError as exc:
        print(f"Failed to tag/push release: {exc}")
        sys.exit(1)

    print(f"Creating GitHub Release v{version}...")
    env = os.environ.copy()
    env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"

    if shutil.which("gh", path=env["PATH"]):
        try:
            subprocess.run(
                ["gh", "release", "create", f"v{version}", "--generate-notes"],
                cwd=ROOT_DIR,
                check=True,
                env=env,
            )
        except subprocess.CalledProcessError as exc:
            print(f"Failed to create GitHub release: {exc}")
            print("The tag was pushed, but you may need to create the release manually on GitHub.")
    else:
        print("GitHub CLI (gh) is not installed. The tag was pushed, but the release could not be created automatically.")

    print(f"Release v{version} deployed successfully!")


if __name__ == "__main__":
    main()
