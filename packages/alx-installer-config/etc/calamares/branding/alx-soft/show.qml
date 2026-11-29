import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#1E2126"
            Column {
                anchors.centerIn: parent
                spacing: 12
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "ALX LITE // BUILT FOR REAL HARDWARE"
                    color: "#3DDC97"
                    font.family: "JetBrains Mono"
                    font.pixelSize: 20
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Fast Debian 13 (trixie) desktop tuned for 2-4 GB RAM laptops with zram and earlyoom."
                    color: "#ECEFF4"
                    font.family: "Inter"
                    font.pixelSize: 14
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#1E2126"
            Column {
                anchors.centerIn: parent
                spacing: 12
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "ON-DEMAND TOOLCHAINS & ALX LINK"
                    color: "#3DDC97"
                    font.family: "JetBrains Mono"
                    font.pixelSize: 20
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Install developer stacks with alx-setup and pair laptops over Tailscale/WireGuard with alx-link."
                    color: "#ECEFF4"
                    font.family: "Inter"
                    font.pixelSize: 14
                }
            }
        }
    }
}
