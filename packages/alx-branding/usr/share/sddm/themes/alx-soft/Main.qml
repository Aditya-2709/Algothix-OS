import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

// ALX Soft SDDM Greeter (Qt6 QML, QT_QUICK_BACKEND=software safe, zero live blur)
// Real users from userModel, real sessions from sessionModel (/usr/share/xsessions), real power actions.
Rectangle {
    id: root
    width: 1366
    height: 768
    readonly property bool isLight: config.mode === "light"
    color: isLight ? "#F2F4F7" : "#0B0D10"

    Image {
        anchors.fill: parent
        source: isLight ? config.backgroundLight : config.background
        fillMode: Image.PreserveAspectCrop
        smooth: false
    }

    // Live system clock (top center, Inter 64px semibold)
    ColumnLayout {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 72
        spacing: 4

        Text {
            id: clockText
            Layout.alignment: Qt.AlignHCenter
            text: Qt.formatTime(new Date(), "HH:mm")
            color: isLight ? "#12161B" : "#ECEFF4"
            font.family: config.font || "Inter"
            font.pixelSize: 64
            font.weight: Font.DemiBold
        }
        Text {
            id: dateText
            Layout.alignment: Qt.AlignHCenter
            text: Qt.formatDate(new Date(), "dddd, MMMM d")
            color: isLight ? "#5B6676" : "#9AA4B2"
            font.family: config.font || "Inter"
            font.pixelSize: 16
        }
        Timer {
            interval: 10000; running: true; repeat: true
            onTriggered: {
                clockText.text = Qt.formatTime(new Date(), "HH:mm")
                dateText.text = Qt.formatDate(new Date(), "dddd, MMMM d")
            }
        }
    }

    // Login Card (flat tonal surface, 1px border, 12px radius — no live blur)
    Rectangle {
        width: 340
        height: 290
        radius: 12
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 40
        color: isLight ? "#FFFFFF" : "#1E2126"
        border.width: 1
        border.color: isLight ? "#DDE1E7" : "#2C323B"

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 24
            spacing: 12

            ComboBox {
                id: userSelect
                Layout.fillWidth: true
                model: userModel
                textRole: "name"
                currentIndex: userModel.lastIndex
            }

            TextField {
                id: passwordField
                Layout.fillWidth: true
                echoMode: TextInput.Password
                placeholderText: "Password"
                focus: true
                onAccepted: sddm.login(userSelect.currentText, passwordField.text, sessionSelect.currentIndex)
            }

            ComboBox {
                id: sessionSelect
                Layout.fillWidth: true
                model: sessionModel
                textRole: "name"
                currentIndex: sessionModel.lastIndex
            }

            Button {
                Layout.fillWidth: true
                text: "Sign in"
                onClicked: sddm.login(userSelect.currentText, passwordField.text, sessionSelect.currentIndex)
            }

            Text {
                id: errorLabel
                Layout.fillWidth: true
                color: isLight ? "#D14343" : "#F26B6B"
                font.pixelSize: 12
                text: ""
                horizontalAlignment: Text.AlignHCenter
            }
        }
    }

    // Bottom power bar (real SDDM actions)
    RowLayout {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        spacing: 16

        Button { text: "Sleep"; visible: sddm.canSuspend; onClicked: sddm.suspend() }
        Button { text: "Restart"; visible: sddm.canReboot; onClicked: sddm.reboot() }
        Button { text: "Shut down"; visible: sddm.canPowerOff; onClicked: sddm.powerOff() }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            errorLabel.text = "Authentication failed."
            passwordField.text = ""
            passwordField.focus = true
        }
    }
}
