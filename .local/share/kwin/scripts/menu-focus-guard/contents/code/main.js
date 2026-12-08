"use strict";

// Pause Focus-Follows-Mouse (switch to ClickToFocus=0) whenever Start Menu / Kickoff / KRunner / Impulse Launcher is open.
const CLICK_TO_FOCUS = 0;

let activeMenus = new Set();
let savedFocusPolicy = null;

function isMenuOrLauncher(win) {
    if (!win) return false;
    const cls = String(win.resourceClass || "").toLowerCase();
    const name = String(win.resourceName || "").toLowerCase();

    if (cls === "impulse-launcher" || name === "impulse-launcher") {
        return true;
    }
    if (cls === "krunner" || name === "krunner") {
        return true;
    }
    if (cls === "plasmashell" || name === "plasmashell") {
        // Match Start Menu (Kickoff) and Plasma panel popups, but NOT desktop background, dock/panel, or notifications
        if (win.desktopWindow || win.dock || win.notification || win.onScreenDisplay || win.tooltip) {
            return false;
        }
        return true;
    }
    return false;
}

function updateFocusPolicy() {
    if (activeMenus.size > 0) {
        if (savedFocusPolicy === null) {
            savedFocusPolicy = options.focusPolicy;
        }
        if (options.focusPolicy !== CLICK_TO_FOCUS) {
            options.focusPolicy = CLICK_TO_FOCUS;
        }
    } else {
        if (savedFocusPolicy !== null) {
            options.focusPolicy = savedFocusPolicy;
            savedFocusPolicy = null;
        }
    }
}

function centerIfImpulse(win) {
    if (!win) return;
    const cls = String(win.resourceClass || "").toLowerCase();
    const name = String(win.resourceName || "").toLowerCase();
    if (cls !== "impulse-launcher" && name !== "impulse-launcher") return;
    try {
        const area = workspace.clientArea(KWin.MaximizeArea, win);
        const g = win.frameGeometry;
        const nx = Math.round(area.x + (area.width - g.width) / 2);
        const ny = Math.round(area.y + (area.height - g.height) / 2);
        win.frameGeometry = { x: nx, y: ny, width: g.width, height: g.height };
    } catch (e) {}
}

function trackMenuWindow(win) {
    if (!isMenuOrLauncher(win)) return;
    const key = win.internalId ? String(win.internalId) : String(win);
    centerIfImpulse(win);

    function syncVisibility() {
        const visible = !win.deleted && !win.minimized && win.visible !== false;
        if (visible) {
            activeMenus.add(key);
        } else {
            activeMenus.delete(key);
        }
        updateFocusPolicy();
    }

    activeMenus.add(key);
    updateFocusPolicy();

    if (win.closed) {
        win.closed.connect(() => {
            activeMenus.delete(key);
            updateFocusPolicy();
        });
    }
    if (win.hiddenChanged) {
        win.hiddenChanged.connect(() => {
            if (win.hidden) {
                activeMenus.delete(key);
            } else {
                activeMenus.add(key);
            }
            updateFocusPolicy();
        });
    }
    if (win.minimizedChanged) {
        win.minimizedChanged.connect(syncVisibility);
    }
}

workspace.windowAdded.connect(trackMenuWindow);
workspace.windowRemoved.connect((win) => {
    if (!win) return;
    const key = win.internalId ? String(win.internalId) : String(win);
    if (activeMenus.delete(key)) {
        updateFocusPolicy();
    }
});

// Check already-open windows on script load
const existing = workspace.windowList ? workspace.windowList() : [];
for (let i = 0; i < existing.length; i++) {
    trackMenuWindow(existing[i]);
}
