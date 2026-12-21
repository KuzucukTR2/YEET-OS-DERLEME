import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation

    function nextSlide() {
        presentation.goToNextSlide();
    }

    Timer {
        id: advanceTimer
        interval: 8000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: nextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D16"
            Column {
                anchors.centerIn: parent
                spacing: 14
                width: parent.width * 0.8
                Text {
                    text: "YEET OS 1.0 \"Anka\" Kuruluyor"
                    color: "#00E5FF"
                    font.pixelSize: 28
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Debian uyumluluğu + XanMod Ultra Çekirdek + Modern KDE Plasma 6 Wayland.\nPardus mirasından doğan yeni nesil yüksek performanslı Linux deneyimi."
                    color: "#CBD5E1"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D16"
            Column {
                anchors.centerIn: parent
                spacing: 14
                width: parent.width * 0.8
                Text {
                    text: "Ultra FPS Oyun & Geliştirici Gücü"
                    color: "#10B981"
                    font.pixelSize: 28
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Steam, Proton, Wine, Vulkan, GameMode, MangoHud, ZRAM ve BBR ağ hızlandırma hazır.\nGCC, Clang, Python, Node.js, Rust, Go ve Docker tek sistemde."
                    color: "#CBD5E1"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#090D16"
            Column {
                anchors.centerIn: parent
                spacing: 14
                width: parent.width * 0.8
                Text {
                    text: "Siber Güvenlik & Sıfır Telemetri"
                    color: "#38BDF8"
                    font.pixelSize: 28
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "UFW güvenlik duvarı, DNS-over-TLS şifreli DNS, AppArmor, Firejail ve yerleşik siber güvenlik araç takımı.\nVerilerin yalnızca sana aittir."
                    color: "#CBD5E1"
                    font.pixelSize: 16
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }
}
