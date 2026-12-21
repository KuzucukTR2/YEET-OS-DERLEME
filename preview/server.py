#!/usr/bin/env python3
"""
YEET OS 1.0 'Anka' - Interactive Live Desktop Preview Server
Serves the Obsidian KDE Plasma 6 Web Desktop and bridges real yeetctl / yeetfetch / ISO files.
"""

import argparse
import json
import mimetypes
import os
import shlex
import subprocess
import sys
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parents[1]
WEB_DIR = Path(__file__).resolve().parent / "web"
ISO_DIR = ROOT_DIR / "iso" / "config"
YEETCTL = ROOT_DIR / "packages" / "yeetctl" / "yeetctl"
YEETFETCH = ROOT_DIR / "packages" / "yeetfetch" / "yeetfetch"


def run_tool(script: Path, *args: str) -> tuple[int, str]:
    try:
        res = subprocess.run(
            [sys.executable, str(script), *args],
            capture_output=True,
            text=True,
            timeout=12,
            encoding="utf-8",
            errors="replace",
        )
        return res.returncode, (res.stdout + res.stderr).strip()
    except Exception as exc:
        return 1, str(exc)


def run_tool_json(script: Path, *args: str) -> dict | list:
    rc, out = run_tool(script, "--json", *args)
    if rc == 0 and out:
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            pass
    return {"error": out or "Komut çalıştırılamadı"}


def read_iso_blueprint() -> dict:
    pkg_lists = []
    total_pkgs = 0
    pkg_dir = ISO_DIR / "package-lists"
    if pkg_dir.exists():
        for f in sorted(pkg_dir.glob("*.list.chroot")):
            pkgs = [
                ln.strip()
                for ln in f.read_text(encoding="utf-8", errors="ignore").splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
            total_pkgs += len(pkgs)
            pkg_lists.append({"file": f.name, "count": len(pkgs), "packages": pkgs})

    hooks = []
    hooks_dir = ISO_DIR / "hooks" / "live"
    if hooks_dir.exists():
        hooks = [f.name for f in sorted(hooks_dir.glob("*.hook.chroot"))]

    sysctl_text = ""
    sysctl_path = ISO_DIR / "includes.chroot" / "etc" / "sysctl.d" / "99-yeetos-ultra.conf"
    if sysctl_path.exists():
        sysctl_text = sysctl_path.read_text(encoding="utf-8", errors="ignore")

    return {
        "base": "Debian 13 (Trixie) amd64 + i386 Multiarch",
        "kernel": "XanMod Ultra (linux-xanmod-x64v3 / x64v2 fallback)",
        "desktop": "KDE Plasma 6 (Wayland) + YEET Obsidian Theme",
        "installer": "Calamares (Qt6 / Türkçe Slayt Gösterisi)",
        "total_core_packages": total_pkgs,
        "package_lists": pkg_lists,
        "hooks": hooks,
        "sysctl_preview": sysctl_text,
        "repo_path": str(ROOT_DIR),
    }


def execute_terminal_command(raw_cmd: str) -> dict:
    cmd_str = raw_cmd.strip()
    if not cmd_str:
        return {"output": ""}

    try:
        parts = shlex.split(cmd_str)
    except ValueError as exc:
        return {"output": f"zsh: sözdizimi hatası: {exc}"}

    head = parts[0].lower()
    rest = parts[1:]

    if head in ("help", "?"):
        return {
            "output": "\n".join(
                [
                    "⚡ YEET OS 1.0 'Anka' Terminal Komutları:",
                    "  yeetfetch                — Sistem ve çekirdek bilgisini göster",
                    "  yeetctl status           — Aktif turbo mod ve donanım özeti",
                    "  yeetctl mode <mod>       — Mod değiştir: ultra | game | dev | cyber | eco",
                    "  yeetctl gaming-check     — Vulkan, GameMode, MangoHud, Proton kontrolü",
                    "  yeetctl sec-audit        — 0-100 Siber güvenlik sertleştirme skoru",
                    "  yeetctl store-list       — YEET Mağaza uygulama kataloğu",
                    "  yeetctl clean            — Önbellek ve sistem temizliği",
                    "  uname -a                 — XanMod çekirdek bilgisi",
                    "  packages                 — ISO paket listesi özeti",
                    "  cat /etc/os-release      — YEET OS kimlik dosyasını oku",
                    "  cat /etc/sysctl.d/99-yeetos-ultra.conf — Ultra performans sysctl ayarları",
                    "  cat /etc/udev/rules.d/60-yeetos-io-scheduler.rules — NVMe/SSD I/O kuralları",
                    "  clear                    — Ekranı temizle",
                ]
            )
        }

    if head == "yeetfetch":
        _, out = run_tool(YEETFETCH, *rest)
        # Strip ANSI escape codes for clean browser rendering
        import re

        clean = re.sub(r"\x1b\[[0-9;]*m", "", out)
        return {"output": clean}

    if head == "yeetctl":
        _, out = run_tool(YEETCTL, *rest)
        return {"output": out, "refresh_state": True}

    if head == "uname":
        return {
            "output": "Linux yeetos 6.12.15-x64v3-xanmod1 #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux"
        }

    if head == "whoami":
        return {"output": "yeet"}

    if head == "pwd":
        return {"output": "/home/yeet"}

    if head == "ls":
        return {
            "output": "Desktop  Documents  Downloads  Games  Projects  CyberLab  .zshrc"
        }

    if head == "packages":
        bp = read_iso_blueprint()
        lines = [f"📦 YEET OS ISO Paket Listeleri (Toplam çekirdek paket: {bp['total_core_packages']} + 32-bit/opsiyonel):"]
        for pl in bp["package_lists"]:
            lines.append(f"  • {pl['file']:<30} ({pl['count']} paket)")
        return {"output": "\n".join(lines)}

    if head == "cat" and rest:
        virtual_map = {
            "/etc/os-release": ISO_DIR / "includes.chroot" / "etc" / "os-release",
            "/etc/sysctl.d/99-yeetos-ultra.conf": ISO_DIR / "includes.chroot" / "etc" / "sysctl.d" / "99-yeetos-ultra.conf",
            "/etc/udev/rules.d/60-yeetos-io-scheduler.rules": ISO_DIR / "includes.chroot" / "etc" / "udev" / "rules.d" / "60-yeetos-io-scheduler.rules",
            "/etc/default/zramswap": ISO_DIR / "includes.chroot" / "etc" / "default" / "zramswap",
            "/etc/gamemode.ini": ISO_DIR / "includes.chroot" / "etc" / "gamemode.ini",
        }
        target = virtual_map.get(rest[0])
        if target and target.exists():
            return {"output": target.read_text(encoding="utf-8", errors="ignore")}
        return {"output": f"cat: {rest[0]}: Dosya bulunamadı (örnek: cat /etc/os-release)"}

    if head == "clear":
        return {"output": "", "clear": True}

    return {
        "output": f"zsh: komut bulunamadı: {head}  (Kullanılabilir komutlar için 'help' yazın)"
    }


class YeetPreviewHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, data: object, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Dosya bulunamadı")
            return
        mime, _ = mimetypes.guess_type(str(path))
        content = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        p = parsed.path

        if p == "/api/system":
            fetch = run_tool_json(YEETFETCH)
            status = run_tool_json(YEETCTL, "status")
            self._send_json({"fetch": fetch, "status": status})
            return

        if p == "/api/gaming-check":
            self._send_json(run_tool_json(YEETCTL, "gaming-check"))
            return

        if p == "/api/sec-audit":
            self._send_json(run_tool_json(YEETCTL, "sec-audit"))
            return

        if p == "/api/store":
            self._send_json({"apps": run_tool_json(YEETCTL, "store-list")})
            return

        if p == "/api/iso-blueprint":
            self._send_json(read_iso_blueprint())
            return

        if p == "/" or p == "":
            self._serve_file(WEB_DIR / "index.html")
            return

        rel = p.lstrip("/")
        target = (WEB_DIR / rel).resolve()
        if str(target).startswith(str(WEB_DIR.resolve())):
            self._serve_file(target)
        else:
            self.send_error(HTTPStatus.FORBIDDEN)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            body = {}

        if parsed.path == "/api/mode":
            mode = str(body.get("mode", "ultra"))
            res = run_tool_json(YEETCTL, "mode", mode)
            self._send_json(res)
            return

        if parsed.path == "/api/clean":
            res = run_tool_json(YEETCTL, "clean")
            self._send_json(res)
            return

        if parsed.path == "/api/terminal":
            cmd = str(body.get("cmd", ""))
            self._send_json(execute_terminal_command(cmd))
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def main() -> int:
    parser = argparse.ArgumentParser(description="YEET OS Canlı Masaüstü Önizleme Sunucusu")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), YeetPreviewHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"⚡ YEET OS 1.0 'Anka' Canlı Masaüstü Önizleme hazır: {url}")
    print("   Kapatmak için Ctrl+C tuşlarına basın.")

    if not args.no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nYEET OS önizleme sunucusu kapatıldı.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
