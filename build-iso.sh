#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# YEET OS 1.0 "Anka" - Master Bootable ISO Builder (Linux / WSL2 / Docker / CI)
# Usage: sudo ./build-iso.sh [x64v3|x64v2|lts|stock]
# ==============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ISO_DIR="${ROOT_DIR}/iso"
DIST_DIR="${ROOT_DIR}/dist"
YEET_VERSION="${YEET_VERSION:-1.0}"
YEET_CODENAME="${YEET_CODENAME:-Anka}"
export YEET_KERNEL_FLAVOR="${1:-${YEET_KERNEL_FLAVOR:-x64v3}}"

if [ "$(id -u)" -ne 0 ]; then
    echo "[YEET OS] Hata: ISO derlemek için root yetkisi gerekir. Şöyle çalıştırın:"
    echo "  sudo ./build-iso.sh ${YEET_KERNEL_FLAVOR}"
    exit 1
fi

echo "=================================================================="
echo "  ⚡ YEET OS ${YEET_VERSION} (${YEET_CODENAME}) Bootable ISO Builder"
echo "  Taban: Debian 13 (Trixie) | Masaüstü: KDE Plasma 6 Wayland"
echo "  Çekirdek Profili: ${YEET_KERNEL_FLAVOR}"
echo "=================================================================="

# 1. Ensure host build dependencies exist on Debian/Ubuntu systems
if command -v apt-get >/dev/null 2>&1; then
    MISSING=()
    for cmd in lb debootstrap mksquashfs xorriso zstd; do
        command -v "$cmd" >/dev/null 2>&1 || MISSING+=("$cmd")
    done
    if [ "${#MISSING[@]}" -gt 0 ]; then
        echo "[YEET OS] Eksik ISO derleme araçları kuruluyor..."
        apt-get update
        apt-get install -y live-build debootstrap squashfs-tools xorriso zstd \
            syslinux-common isolinux grub-efi-amd64-bin grub-pc-bin mtools dosfstools curl ca-certificates
    fi
fi

# 2. Sync native YEET OS tools & apps into chroot overlay (single source of truth)
BIN_OVERLAY="${ISO_DIR}/config/includes.chroot/usr/local/bin"
mkdir -p "${BIN_OVERLAY}"
cp -f "${ROOT_DIR}/packages/yeetfetch/yeetfetch" "${BIN_OVERLAY}/yeetfetch"
cp -f "${ROOT_DIR}/packages/yeetctl/yeetctl" "${BIN_OVERLAY}/yeetctl"
cp -f "${ROOT_DIR}/packages/yeet-control-center/yeet-control-center" "${BIN_OVERLAY}/yeet-control-center"
cp -f "${ROOT_DIR}/packages/yeet-store/yeet-store" "${BIN_OVERLAY}/yeet-store"
cp -f "${ROOT_DIR}/packages/yeet-welcome/yeet-welcome" "${BIN_OVERLAY}/yeet-welcome"
chmod 755 "${BIN_OVERLAY}"/yeet*

# 3. Ensure executable permissions on live-build control scripts & chroot hooks
chmod 755 "${ISO_DIR}/auto/config" "${ISO_DIR}/auto/build" "${ISO_DIR}/auto/clean"
chmod 755 "${ISO_DIR}"/config/hooks/live/*.hook.chroot

# 4. Write selected kernel flavor into chroot env file for hook 0200
mkdir -p "${ISO_DIR}/config/includes.chroot/etc"
echo "YEET_KERNEL_FLAVOR=${YEET_KERNEL_FLAVOR}" > "${ISO_DIR}/config/includes.chroot/etc/yeetos-build.env"

# 5. Clean, configure and build the bootable hybrid ISO
cd "${ISO_DIR}"
lb clean --purge || true
lb config
lb build

# 6. Collect final ISO artifact & SHA256 checksum
mkdir -p "${DIST_DIR}"
ISO_OUT="$(find "${ISO_DIR}" -maxdepth 1 -type f -name '*.iso' | head -n 1)"
if [ -z "${ISO_OUT}" ] || [ ! -f "${ISO_OUT}" ]; then
    echo "[YEET OS] HATA: ISO çıktısı oluşturulamadı! Lütfen iso/build.log dosyasını inceleyin." >&2
    exit 1
fi

FINAL_NAME="YEET-OS-${YEET_VERSION}-${YEET_CODENAME}-${YEET_KERNEL_FLAVOR}-amd64.iso"
mv -f "${ISO_OUT}" "${DIST_DIR}/${FINAL_NAME}"
(cd "${DIST_DIR}" && sha256sum "${FINAL_NAME}" > "${FINAL_NAME}.sha256")

echo "=================================================================="
echo "  ✓ YEET OS ISO BAŞARIYLA OLUŞTURULDU!"
echo "  Dosya : ${DIST_DIR}/${FINAL_NAME}"
echo "  SHA256: ${DIST_DIR}/${FINAL_NAME}.sha256"
echo "  USB Yazdırma: Ventoy veya Rufus (DD Modu) ile USB'ye yazdırabilirsiniz."
echo "=================================================================="
