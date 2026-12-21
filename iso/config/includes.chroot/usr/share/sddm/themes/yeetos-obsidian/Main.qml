import QtQuick 2.15
import QtQuick.Controls 2.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#090D16"

    Image {
        anchors.fill: parent
        source: config.background || "background.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    Rectangle {
        anchors.fill: parent
        color: "#88090D16"
    }

    Rectangle {
        width: 420
        height: 460
        anchors.centerIn: parent
        radius: 24
        color: "#CC0F172A"
        border.color: "#4400E5FF"
        border.width: 1

        Column {
            anchors.centerIn: parent
            spacing: 18
            width: parent.width - 64

            Image {
                source: config.logo || "logo.jpg"
                width: 96
                height: 96
                fillMode: Image.PreserveAspectFit
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Text {
                text: "YEET OS 1.0"
                color: "#00E5FF"
                font.pixelSize: 26
                font.bold: true
                anchors.horizontalCenter: parent.horizontalCenter
            }

            Text {
                text: Qt.formatTime(new Date(), "HH:mm") + "  •  Anka Wayland"
                color: "#94A3B8"
                font.pixelSize: 13
                anchors.horizontalCenter: parent.horizontalCenter
            }

            TextField {
                id: userField
                width: parent.width
                placeholderText: "Kullanıcı adı"
                text: userModel.lastUser
                color: "#F8FAFC"
                background: Rectangle {
                    radius: 12
                    color: "#1E293B"
                    border.color: userField.activeFocus ? "#00E5FF" : "#334155"
                }
            }

            TextField {
                id: passField
                width: parent.width
                placeholderText: "Parola"
                echoMode: TextInput.Password
                color: "#F8FAFC"
                Keys.onReturnPressed: sddm.login(userField.text, passField.text, sessionModel.lastIndex)
                background: Rectangle {
                    radius: 12
                    color: "#1E293B"
                    border.color: passField.activeFocus ? "#00E5FF" : "#334155"
                }
            }

            Button {
                width: parent.width
                height: 44
                text: "Oturum Aç"
                onClicked: sddm.login(userField.text, passField.text, sessionModel.lastIndex)
                background: Rectangle {
                    radius: 12
                    color: parent.hovered ? "#10B981" : "#00E5FF"
                }
                contentItem: Text {
                    text: parent.text
                    color: "#090D16"
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
            }
        }
    }
}
