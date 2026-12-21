# ⚡ YEET OS 1.0 "Anka"

> **Pardus'un `.deb` uyumluluğu ve Türkçe masaüstü mirasını alıp; XanMod Ultra Çekirdek, KDE Plasma 6 Wayland, Oyun/FPS Motoru, Geliştirici İş İstasyonu ve Siber Güvenlik Kalkanı ile bambaşka bir seviyeye taşıyan yeni nesil Linux dağıtımı.**

---

## Neden YEET OS? (Pardus ile Karşılaştırma)

| Özellik | Klasik Pardus | ⚡ YEET OS 1.0 "Anka" |
| :--- | :--- | :--- |
| **Taban & Program Uyumluluğu** | Debian (`.deb` / APT) | **Debian 13 (Trixie) + 32-bit `i386` Multiarch + Flatpak (Flathub) + AppImage** |
| **Linux Çekirdeği** | Standart Debian Çekirdeği | **XanMod Ultra (`x64v3` / `x64v2`) — Düşük Gecikme, BORE/EEVDF, 1000Hz, NTSYNC** |
| **Masaüstü Ortamı** | XFCE / Klasik GNOME | **KDE Plasma 6 (Wayland)** — Özel **YEET Obsidian** cam efektli tema + `AllowTearing` |
| **Performans & Bellek** | Varsayılan ayarlar | **ZSTD ZRAM (%50)**, **TCP BBR + FQ**, Akıllı NVMe/SSD/HDD I/O kuralları, `earlyoom`, `irqbalance`, ZSTD Initramfs hızlı açılış |
| **Oyun & Windows Uyumluluğu** | Manuel kurulum gerekir | **Steam + Proton + Wine + Lutris + Vulkan + GameMode + MangoHud + Gamescope** hazır |
| **Yazılım & Geliştirme** | Temel araçlar | **GCC, Clang, Python 3, Node.js, Go, Rust, Docker, Podman, Neovim, Zsh, VS Code deposu** hazır |
| **Siber Güvenlik & Gizlilik** | Temel güvenlik | **UFW + AppArmor + Fail2Ban + Firejail + DNS-over-TLS + Sıfır Telemetri** + Nmap, Wireshark, Hashcat, SQLmap, Hydra, John, Binwalk, Radare2 |
| **Yerel Türkçe Araçlar** | Pardus Mağaza / Güç Yöneticisi | **`yeetctl` CLI**, **`yeetfetch`**, PyQt6 **YEET Turbo Kontrol Merkezi**, **YEET Mağaza**, **YEET Hoş Geldiniz** |

---

## Gerçek Boot Edilebilir `.ISO` Nasıl Üretilir?

### Yöntem 1 (En Kolay — Windows'ta Hiçbir Şey Kurmadan): GitHub Actions Bulut Derleyici
1. Bu klasörü yeni bir GitHub reposuna gönder (`git init && git add . && git commit -m "YEET OS 1.0 Anka"`).
2. GitHub'da **Actions** sekmesine gir → **Build YEET OS Bootable ISO** iş akışını seç → **Run workflow** butonuna bas.
3. Yaklaşık 15–20 dakika içinde gerçek, UEFI & BIOS uyumlu `YEET-OS-1.0-Anka-x64v3-amd64.iso` dosyasını **Artifacts** bölümünden indir!

### Yöntem 2: Windows'ta WSL2 veya Docker ile Yerel Derleme
```powershell
# WSL2 Debian kuruluysa:
.\build-windows.ps1 -Action wsl-iso -KernelFlavor x64v3

# Veya Docker Desktop kuruluysa:
.\build-windows.ps1 -Action docker-iso -KernelFlavor x64v3
```

### Yöntem 3: Doğrudan Linux Makinede Derleme
```bash
sudo ./build-iso.sh x64v3   # Modern CPU'lar (Haswell/Ryzen+)
# veya eski işlemciler için:
sudo ./build-iso.sh x64v2
```

### USB Belleğe Yazdırma ve Gerçek PC'ye Kurulum
- **Ventoy** (önerilen) kurulu USB'ye `.iso` dosyasını doğrudan sürükle-bırak yap veya **Rufus** ile **DD Yansıma Modu**nda yazdır.
- Bilgisayarı USB'den başlat → **YEET OS Canlı Masaüstü** açılır → Masaüstündeki **"YEET OS Kur"** (Calamares) simgesiyle 5 dakikada diske kur!

---

## Windows'ta Hemen Canlı Önizleme ve Test

ISO'yu derlemeden önce YEET OS'un masaüstünü, pencere yöneticisini, **YEET Turbo Kontrol Merkezi**'ni, **YEET Mağaza**'yı, **Siber Güvenlik Kalkanı**'nı, **Terminal (`yeetfetch` / `yeetctl`)** ve **Calamares Kurulum Sihirbazı**'nı doğrudan bilgisayarında canlı deneyimleyebilirsin:

```powershell
python preview\server.py
```

### Yerel CLI Araçlarını Deneme
```powershell
python packages\yeetfetch\yeetfetch
python packages\yeetctl\yeetctl status
python packages\yeetctl\yeetctl gaming-check
python packages\yeetctl\yeetctl sec-audit
python packages\yeetctl\yeetctl mode game
```

### Otomatik Doğrulama Testleri
```powershell
python tests\validate_os.py
```

---

## Proje Mimarisi

- `iso/` — Debian 13 `live-build` yapılandırması, paket listeleri, XanMod/multiarch/branding chroot kancaları, `sysctl` ultra performans ayarları, `udev` I/O kuralları, KDE Plasma 6 Obsidian teması, Plymouth, GRUB2, SDDM ve Calamares grafik kurucusu.
- `packages/` — YEET OS'un yerel Python & PyQt6 sistem uygulamaları (`yeetctl`, `yeetfetch`, `yeet-control-center`, `yeet-store`, `yeet-welcome`).
- `preview/` — Windows'tan doğrudan açılabilen, gerçek `yeetctl` ve `yeetfetch` backend'ine bağlı interaktif YEET OS Masaüstü Ortamı.
- `tests/` — Tüm ISO dosyalarını, satır sonlarını (LF), paket listelerini, `sysctl`/YAML yapılandırmalarını ve Python araçlarını doğrulayan test paketi.
