#!/usr/bin/env python3
"""
YEET OS 1.0 'Anka' - Automated Distribution & Runtime Verification Suite
Checks file integrity, LF line endings for Linux builds, sysctl syntax,
Python syntax, native CLI outputs, and live preview server API endpoints.
"""

import json
import py_compile
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if cond:
        print(f"  [PASS] {msg}")
    else:
        print(f"  [FAIL] {msg}")
        ERRORS.append(msg)


def verify_required_files() -> None:
    print("\n1. Checking required YEET OS repository & ISO files...")
    required = [
        "build-iso.sh",
        "build-windows.ps1",
        "Dockerfile",
        "README.md",
        ".github/workflows/build-iso.yml",
        "iso/auto/config",
        "iso/auto/build",
        "iso/auto/clean",
        "iso/config/package-lists/00-core.list.chroot",
        "iso/config/package-lists/10-desktop-kde6.list.chroot",
        "iso/config/package-lists/20-gaming.list.chroot",
        "iso/config/package-lists/30-dev.list.chroot",
        "iso/config/package-lists/40-cybersec.list.chroot",
        "iso/config/package-lists/50-daily-tr.list.chroot",
        "iso/config/package-lists/60-performance.list.chroot",
        "iso/config/hooks/live/0100-enable-i386-and-repos.hook.chroot",
        "iso/config/hooks/live/0200-install-xanmod-kernel.hook.chroot",
        "iso/config/hooks/live/0300-install-yeet-apps.hook.chroot",
        "iso/config/hooks/live/0400-apply-tuning-and-security.hook.chroot",
        "iso/config/hooks/live/0500-branding-kde6-theme.hook.chroot",
        "iso/config/hooks/live/0600-configure-calamares.hook.chroot",
        "iso/config/includes.chroot/etc/os-release",
        "iso/config/includes.chroot/etc/sysctl.d/99-yeetos-ultra.conf",
        "iso/config/includes.chroot/etc/udev/rules.d/60-yeetos-io-scheduler.rules",
        "iso/config/includes.chroot/etc/default/zramswap",
        "iso/config/includes.chroot/etc/gamemode.ini",
        "iso/config/includes.chroot/etc/calamares/settings.conf",
        "iso/config/includes.chroot/etc/calamares/branding/yeetos/branding.desc",
        "iso/config/includes.chroot/usr/share/wallpapers/yeetos/yeetos-flagship.jpg",
        "iso/config/includes.chroot/usr/share/pixmaps/yeetos-emblem.jpg",
        "iso/config/includes.chroot/usr/share/plymouth/themes/yeetos/yeetos.plymouth",
        "iso/config/includes.chroot/usr/share/grub/themes/yeetos/theme.txt",
        "iso/config/includes.chroot/usr/share/sddm/themes/yeetos-obsidian/Main.qml",
        "iso/config/includes.chroot/usr/share/color-schemes/YeetObsidian.colors",
        "iso/config/includes.chroot/usr/share/plasma/look-and-feel/org.yeetos.obsidian/metadata.json",
        "packages/yeetfetch/yeetfetch",
        "packages/yeetctl/yeetctl",
        "packages/yeet-control-center/yeet-control-center",
        "packages/yeet-store/yeet-store",
        "packages/yeet-welcome/yeet-welcome",
        "preview/server.py",
        "preview/web/index.html",
        "preview/web/styles.css",
        "preview/web/app.js",
    ]
    missing = [p for p in required if not (ROOT / p).exists()]
    check(len(missing) == 0, f"All {len(required)} core files present" + (f" (missing: {missing})" if missing else ""))


def verify_linux_line_endings() -> None:
    print("\n2. Checking strict LF (Unix) line endings on Linux scripts & ISO configs...")
    targets = [
        ROOT / "build-iso.sh",
        ROOT / "iso/auto/config",
        ROOT / "iso/auto/build",
        ROOT / "iso/auto/clean",
        *sorted((ROOT / "iso/config/hooks/live").glob("*.hook.chroot")),
        *sorted((ROOT / "iso/config/package-lists").glob("*.list.chroot")),
        ROOT / "packages/yeetfetch/yeetfetch",
        ROOT / "packages/yeetctl/yeetctl",
        ROOT / "packages/yeet-control-center/yeet-control-center",
        ROOT / "packages/yeet-store/yeet-store",
        ROOT / "packages/yeet-welcome/yeet-welcome",
    ]
    crlf_files = [str(p.relative_to(ROOT)) for p in targets if b"\r\n" in p.read_bytes()]
    check(len(crlf_files) == 0, f"Zero CRLF files across {len(targets)} Linux scripts" + (f" (CRLF found: {crlf_files})" if crlf_files else ""))


def verify_configs_syntax() -> None:
    print("\n3. Checking sysctl, JSON metadata & Python syntax...")
    sysctl_path = ROOT / "iso/config/includes.chroot/etc/sysctl.d/99-yeetos-ultra.conf"
    bad_lines = []
    for idx, raw in enumerate(sysctl_path.read_text(encoding="utf-8").splitlines(), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        if "=" not in ln:
            bad_lines.append((idx, ln))
    check(len(bad_lines) == 0, f"sysctl config syntax valid ({sysctl_path.name})")

    meta_path = ROOT / "iso/config/includes.chroot/usr/share/plasma/look-and-feel/org.yeetos.obsidian/metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    check(meta.get("KPlugin", {}).get("Id") == "org.yeetos.obsidian", "Plasma 6 Global Theme metadata.json valid")

    py_files = [
        ROOT / "packages/yeetfetch/yeetfetch",
        ROOT / "packages/yeetctl/yeetctl",
        ROOT / "packages/yeet-control-center/yeet-control-center",
        ROOT / "packages/yeet-store/yeet-store",
        ROOT / "packages/yeet-welcome/yeet-welcome",
        ROOT / "preview/server.py",
        ROOT / "tests/validate_os.py",
    ]
    for pf in py_files:
        py_compile.compile(str(pf), doraise=True)
    check(True, f"All {len(py_files)} Python scripts compile cleanly")


def verify_cli_tools() -> None:
    print("\n4. Executing native yeetfetch & yeetctl tools...")
    res = subprocess.run([sys.executable, str(ROOT / "packages/yeetfetch/yeetfetch"), "--json"], capture_output=True, text=True, check=True)
    fetch_data = json.loads(res.stdout)
    os_name = fetch_data.get("os", "")
    check(bool(os_name), f"yeetfetch --json returned OS: {os_name}")

    for args, key in [
        (["--json", "status"], "mode"),
        (["--json", "gaming-check"], "ready_count"),
        (["--json", "sec-audit"], "score"),
        (["--json", "store-list"], None),
        (["--json", "mode", "game"], "mode"),
        (["--json", "mode", "ultra"], "mode"),
    ]:
        r = subprocess.run([sys.executable, str(ROOT / "packages/yeetctl/yeetctl"), *args], capture_output=True, text=True, check=True)
        parsed = json.loads(r.stdout)
        if key is None:
            check(isinstance(parsed, list) and len(parsed) >= 12, f"yeetctl {' '.join(args)} returned {len(parsed)} apps")
        else:
            check(key in parsed, f"yeetctl {' '.join(args)} valid ({key}={parsed.get(key)})")


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def verify_preview_server() -> None:
    print("\n5. Integration testing interactive YEET OS Preview server...")
    port = find_free_port()
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "preview/server.py"), "--port", str(port), "--no-browser"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        base = f"http://127.0.0.1:{port}"
        ready = False
        for _ in range(30):
            try:
                with urllib.request.urlopen(base + "/api/system", timeout=1) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                time.sleep(0.15)
        check(ready, f"Preview server booted cleanly on port {port}")

        for ep in ["/", "/api/system", "/api/gaming-check", "/api/sec-audit", "/api/store", "/api/iso-blueprint"]:
            with urllib.request.urlopen(base + ep, timeout=5) as resp:
                body = resp.read()
                check(resp.status == 200 and len(body) > 20, f"GET {ep} -> 200 OK ({len(body)} bytes)")

        req = urllib.request.Request(
            base + "/api/terminal",
            data=json.dumps({"cmd": "cat /etc/os-release"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            check("YEET OS 1.0" in payload.get("output", ""), "POST /api/terminal reads real /etc/os-release")
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def main() -> int:
    print("============================================================")
    print("  YEET OS 1.0 'Anka' — Automated Validation Suite")
    print("============================================================")
    verify_required_files()
    verify_linux_line_endings()
    verify_configs_syntax()
    verify_cli_tools()
    verify_preview_server()

    print("\n============================================================")
    if ERRORS:
        print(f"  FAILED ({len(ERRORS)} error(s)):")
        for err in ERRORS:
            print(f"   - {err}")
        return 1
    print("  ALL CHECKS PASSED! YEET OS 1.0 'Anka' is ready to build & run.")
    print("============================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
