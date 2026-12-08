import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.taskmanager as TaskManager
import org.kde.plasma.workspace.dbus as DBus

PlasmoidItem {
    id: root

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    TaskManager.VirtualDesktopInfo {
        id: virtualDesktopInfo
    }

    TaskManager.TasksModel {
        id: tasksModel
        filterByVirtualDesktop: false
        filterByActivity: false
        filterByScreen: false
        groupMode: TaskManager.TasksModel.GroupDisabled
    }

    property var occupiedMap: ({})

    function refreshOccupied() {
        var map = {};
        var count = tasksModel.count;
        for (var i = 0; i < count; i++) {
            var idx = tasksModel.index(i, 0);
            var isWindow = tasksModel.data(idx, TaskManager.AbstractTasksModel.IsWindow);
            if (!isWindow) continue;
            var desktops = tasksModel.data(idx, TaskManager.AbstractTasksModel.VirtualDesktops);
            if (desktops && desktops.length > 0) {
                for (var j = 0; j < desktops.length; j++) {
                    map[String(desktops[j])] = true;
                }
            }
        }
        root.occupiedMap = map;
    }

    Connections {
        target: tasksModel
        function onCountChanged() { root.refreshOccupied(); }
        function onDataChanged() { root.refreshOccupied(); }
        function onModelReset() { root.refreshOccupied(); }
    }

    Component.onCompleted: refreshOccupied()

    function activateDesktopNumber(num) {
        var total = Math.max(1, virtualDesktopInfo.numberOfDesktops);
        var n = Math.max(1, Math.min(total, num));
        DBus.SessionBus.asyncCall({
            "service": "org.kde.KWin",
            "path": "/KWin",
            "iface": "org.kde.KWin",
            "member": "setCurrentDesktop",
            "arguments": [new DBus.int32(n)]
        });
    }

    function toggleWmMode() {
        DBus.SessionBus.asyncCall({
            "service": "org.kde.kglobalaccel",
            "path": "/component/wm_mode_toggle_desktop",
            "iface": "org.kde.kglobalaccel.Component",
            "member": "invokeShortcut",
            "arguments": [new DBus.string("_launch")]
        });
    }

    function currentDesktopIndex() {
        var ids = virtualDesktopInfo.desktopIds;
        var cur = String(virtualDesktopInfo.currentDesktop);
        for (var i = 0; i < ids.length; i++) {
            if (String(ids[i]) === cur) return i;
        }
        return 0;
    }

    fullRepresentation: Item {
        id: bar
        readonly property int desktopCount: Math.max(1, virtualDesktopInfo.numberOfDesktops)
        readonly property bool isTiling: desktopCount > 1

        implicitWidth: pillTrack.implicitWidth + 6
        implicitHeight: 34
        Layout.minimumWidth: implicitWidth
        Layout.preferredWidth: implicitWidth
        Layout.maximumWidth: implicitWidth
        Layout.fillHeight: true

        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.NoButton
            onWheel: (wheel) => {
                if (!bar.isTiling) return;
                var cur = root.currentDesktopIndex() + 1;
                if (wheel.angleDelta.y > 0) {
                    root.activateDesktopNumber(cur - 1);
                } else if (wheel.angleDelta.y < 0) {
                    root.activateDesktopNumber(cur + 1);
                }
            }
        }

        Rectangle {
            id: pillTrack
            anchors.centerIn: parent
            implicitWidth: row.implicitWidth + 10
            implicitHeight: 30
            radius: height / 2
            color: Qt.rgba(Kirigami.Theme.backgroundColor.r, Kirigami.Theme.backgroundColor.g, Kirigami.Theme.backgroundColor.b, 0.58)
            border.width: 1
            border.color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.12)

            Row {
                id: row
                anchors.centerIn: parent
                spacing: 3

                // 1-Click Mode Toggle Button (Tiling <-> Desktop) with crisp KDE symbolic icon
                Rectangle {
                    id: modeBtn
                    width: 24
                    height: 24
                    radius: height / 2
                    anchors.verticalCenter: parent.verticalCenter
                    color: modeMouse.containsMouse
                        ? Qt.rgba(Kirigami.Theme.highlightColor.r, Kirigami.Theme.highlightColor.g, Kirigami.Theme.highlightColor.b, 0.35)
                        : bar.isTiling
                            ? Qt.rgba(Kirigami.Theme.highlightColor.r, Kirigami.Theme.highlightColor.g, Kirigami.Theme.highlightColor.b, 0.22)
                            : Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.10)

                    Behavior on color { ColorAnimation { duration: 150 } }

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 14
                        height: 14
                        source: bar.isTiling ? "view-grid-symbolic" : "window-restore-symbolic"
                        isMask: true
                        color: bar.isTiling ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
                    }

                    MouseArea {
                        id: modeMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.toggleWmMode()
                    }
                }

                // Subtle divider between toggle icon and 1..N workspace pills
                Rectangle {
                    visible: bar.isTiling
                    width: 1
                    height: 14
                    anchors.verticalCenter: parent.verticalCenter
                    color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.18)
                }

                // Numbered 1..N Workspace Pills (1 to end!)
                Repeater {
                    model: bar.isTiling ? bar.desktopCount : 0

                    delegate: Rectangle {
                        id: wsPill
                        required property int index

                        readonly property string desktopId: (index < virtualDesktopInfo.desktopIds.length)
                            ? String(virtualDesktopInfo.desktopIds[index])
                            : ""
                        readonly property bool isActive: desktopId !== "" && desktopId === String(virtualDesktopInfo.currentDesktop)
                        readonly property bool isOccupied: desktopId !== "" && Boolean(root.occupiedMap[desktopId])
                        readonly property bool isHovered: mouseArea.containsMouse

                        width: isActive ? 28 : 22
                        height: 22
                        radius: height / 2
                        anchors.verticalCenter: parent.verticalCenter

                        color: isActive
                            ? Kirigami.Theme.highlightColor
                            : isHovered
                                ? Qt.rgba(Kirigami.Theme.highlightColor.r, Kirigami.Theme.highlightColor.g, Kirigami.Theme.highlightColor.b, 0.28)
                                : isOccupied
                                    ? Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.16)
                                    : "transparent"

                        Behavior on width {
                            NumberAnimation { duration: 180; easing.type: Easing.OutCubic }
                        }
                        Behavior on color {
                            ColorAnimation { duration: 150 }
                        }

                        Text {
                            anchors.centerIn: parent
                            text: String(wsPill.index + 1)
                            font.family: "Nunito"
                            font.pixelSize: 11
                            font.weight: wsPill.isActive ? Font.Bold : (wsPill.isOccupied ? Font.DemiBold : Font.Normal)
                            color: wsPill.isActive
                                ? Kirigami.Theme.highlightedTextColor
                                : wsPill.isOccupied
                                    ? Kirigami.Theme.textColor
                                    : Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.55)
                        }

                        MouseArea {
                            id: mouseArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: root.activateDesktopNumber(wsPill.index + 1)
                        }
                    }
                }
            }
        }
    }
}
