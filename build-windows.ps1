<#
.SYNOPSIS
    YEET OS 1.0 "Anka" - Windows Yardimci Araci (Canli Onizleme, Dogrulama, WSL2/Docker ISO Derleyici)
#>
param(
    [ValidateSet("menu", "preview", "validate", "fetch", "docker-iso", "wsl-iso")]
    [string]$Action = "menu",
    [ValidateSet("x64v3", "x64v2", "lts", "stock")]
    [string]$KernelFlavor = "x64v3"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

function Show-Banner {
    Write-Host ""
    Write-Host "  ================================================================" -ForegroundColor Cyan
    Write-Host "    YEET OS 1.0 'Anka'  |  Windows Control & ISO Builder Utility" -ForegroundColor Cyan
    Write-Host "    Debian 13 + XanMod Ultra Kernel + KDE Plasma 6 Wayland" -ForegroundColor DarkCyan
    Write-Host "  ================================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Start-Preview {
    Write-Host "[YEET OS] Interaktif Masaustu Onizleme baslatiliyor..." -ForegroundColor Green
    python "$Root\preview\server.py"
}

function Invoke-Validate {
    Write-Host "[YEET OS] Tum ISO yapilandirmalari ve yerel uygulamalar dogrulaniyor..." -ForegroundColor Cyan
    python "$Root\tests\validate_os.py"
}

function Invoke-Fetch {
    python "$Root\packages\yeetfetch\yeetfetch"
    Write-Host ""
    python "$Root\packages\yeetctl\yeetctl" status
    Write-Host ""
    python "$Root\packages\yeetctl\yeetctl" sec-audit
    Write-Host ""
    python "$Root\packages\yeetctl\yeetctl" gaming-check
}

function Build-WithDocker {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        Write-Host "[HATA] Docker kurulu degil. Docker Desktop kurabilir veya GitHub Actions ile bulutta ucretsiz ISO uretebilirsiniz." -ForegroundColor Red
        return
    }
    Write-Host "[YEET OS] Docker (debian:trixie) icinde gercek ISO derleniyor (Kernel: $KernelFlavor)..." -ForegroundColor Green
    docker build -t yeetos-builder "$Root"
    docker run --rm --privileged -v "${Root}:/workspace" -e "YEET_KERNEL_FLAVOR=$KernelFlavor" yeetos-builder $KernelFlavor
}

function Build-WithWSL {
    $wslCheck = wsl -l -q 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[BILGI] Bilgisayarinda henuz WSL2 Linux kurulu degil." -ForegroundColor Yellow
        Write-Host "Kurmak icin Yonetici PowerShell'de su komutu calistirip bilgisayari yeniden baslatabilirsin:" -ForegroundColor White
        Write-Host "  wsl --install -d Debian" -ForegroundColor Cyan
        Write-Host "Alternatif: Bu klasoru GitHub'a yukle ve Actions > 'Build YEET OS Bootable ISO' butonuna basarak 15 dakikada ucretsiz .iso indir!" -ForegroundColor Green
        return
    }
    $unixPath = "/mnt/" + $Root.Substring(0, 1).ToLower() + ($Root.Substring(2) -replace '\\', '/')
    Write-Host "[YEET OS] WSL2 icinde gercek ISO derleniyor: $unixPath" -ForegroundColor Green
    wsl -e bash -c "cd '$unixPath' && sudo ./build-iso.sh $KernelFlavor"
}

Show-Banner

if ($Action -eq "menu") {
    Write-Host "  [1] Interaktif YEET OS Masaustu Onizlemesini Baslat (Tarayicida Canli)" -ForegroundColor White
    Write-Host "  [2] yeetfetch & yeetctl Araclarini Calistir" -ForegroundColor White
    Write-Host "  [3] Tum OS Yapilandirmalarini Dogrula (Test Suite)" -ForegroundColor White
    Write-Host "  [4] Docker ile Gercek Bootable .ISO Derle" -ForegroundColor White
    Write-Host "  [5] WSL2 (Debian/Ubuntu) ile Gercek Bootable .ISO Derle" -ForegroundColor White
    Write-Host ""
    $choice = Read-Host "Seciminiz (1-5)"
    switch ($choice) {
        "1" { Start-Preview }
        "2" { Invoke-Fetch }
        "3" { Invoke-Validate }
        "4" { Build-WithDocker }
        "5" { Build-WithWSL }
        default { Write-Host "Gecersiz secim." -ForegroundColor Yellow }
    }
} elseif ($Action -eq "preview") { Start-Preview }
elseif ($Action -eq "validate") { Invoke-Validate }
elseif ($Action -eq "fetch") { Invoke-Fetch }
elseif ($Action -eq "docker-iso") { Build-WithDocker }
elseif ($Action -eq "wsl-iso") { Build-WithWSL }
