#!/usr/bin/env python3
"""Generate an AyuGram / Telegram Desktop Material You Dark theme from Plasma's MaterialYouDark.colors."""

import configparser
import os
import zipfile


def clamp(v: int) -> int:
    return max(0, min(255, int(v)))


def parse_color(raw: str) -> tuple[int, int, int]:
    raw = raw.strip()
    if raw.startswith("#") and len(raw) == 7:
        return int(raw[1:3], 16), int(raw[3:5], 16), int(raw[5:7], 16)
    parts = [int(x.strip()) for x in raw.split(",")[:3]]
    return parts[0], parts[1], parts[2]


def hex_rgb(rgb: tuple[int, int, int], alpha: str = "") -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}{alpha}"


def mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        clamp(c1[0] * (1 - t) + c2[0] * t),
        clamp(c1[1] * (1 - t) + c2[1] * t),
        clamp(c1[2] * (1 - t) + c2[2] * t),
    )


def main() -> None:
    colors_path = os.path.expanduser("~/.local/share/color-schemes/MaterialYouDark.colors")
    if not os.path.exists(colors_path):
        raise SystemExit(f"Color scheme not found: {colors_path}")

    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(colors_path, encoding="utf-8")

    bg_view = parse_color(cfg.get("Colors:View", "BackgroundNormal", fallback="#141118"))
    bg_win = parse_color(cfg.get("Colors:Window", "BackgroundNormal", fallback="#1b1620"))
    bg_btn = parse_color(cfg.get("Colors:Button", "BackgroundNormal", fallback="#251d29"))
    bg_btn_alt = parse_color(cfg.get("Colors:Button", "BackgroundAlternate", fallback="#2e2436"))
    fg = parse_color(cfg.get("Colors:View", "ForegroundNormal", fallback="#f0e0f5"))
    fg_muted = parse_color(cfg.get("Colors:View", "ForegroundInactive", fallback="#9a8ca0"))
    accent = parse_color(cfg.get("Colors:Selection", "BackgroundNormal", fallback="#c993f2"))
    accent_focus = parse_color(cfg.get("Colors:Button", "DecorationFocus", fallback="#e2b6ff"))
    accent_fg = parse_color(cfg.get("Colors:Selection", "ForegroundNormal", fallback="#141118"))
    neg = parse_color(cfg.get("Colors:View", "ForegroundNegative", fallback="#ff6a9d"))

    bg_deep = mix(bg_view, (0, 0, 0), 0.18)
    bg_hover = mix(bg_win, accent_focus, 0.08)
    bg_active = mix(bg_win, accent, 0.22)
    msg_in = mix(bg_win, bg_btn, 0.55)
    msg_in_sel = mix(msg_in, accent, 0.25)
    msg_out = mix(bg_win, accent, 0.24)
    msg_out_sel = mix(bg_win, accent, 0.36)
    border = mix(bg_win, fg, 0.10)

    theme_text = f"""// Auto-generated Material You Dark theme for AyuGram / Telegram Desktop
windowBg: {hex_rgb(bg_win)};
windowFg: {hex_rgb(fg)};
windowBgOver: {hex_rgb(bg_hover)};
windowBgRipple: {hex_rgb(bg_btn_alt)};
windowFgOver: {hex_rgb(fg)};
windowSubTextFg: {hex_rgb(fg_muted)};
windowSubTextFgOver: {hex_rgb(fg)};
windowBoldFg: {hex_rgb(fg)};
windowBoldFgOver: {hex_rgb(fg)};
windowBgActive: {hex_rgb(accent)};
windowFgActive: {hex_rgb(accent_fg)};
windowActiveTextFg: {hex_rgb(accent_focus)};
windowShadowFg: #000000;
windowShadowFgFallback: #000000;
shadowFg: #00000030;
slideFadeOutBg: #00000044;
slideFadeOutShadowFg: windowShadowFg;

imageBg: #000000;
imageBgTransparent: #ffffff;

activeButtonBg: {hex_rgb(accent)};
activeButtonBgOver: {hex_rgb(accent_focus)};
activeButtonBgRipple: {hex_rgb(mix(accent, bg_win, 0.2))};
activeButtonFg: {hex_rgb(accent_fg)};
activeButtonFgOver: {hex_rgb(accent_fg)};
activeButtonSecondaryFg: {hex_rgb(mix(accent_fg, fg, 0.25))};
activeButtonSecondaryFgOver: {hex_rgb(accent_fg)};
activeLineFg: {hex_rgb(accent_focus)};
activeLineFgError: {hex_rgb(neg)};

lightButtonBg: {hex_rgb(bg_win)};
lightButtonBgOver: {hex_rgb(bg_hover)};
lightButtonBgRipple: {hex_rgb(bg_btn_alt)};
lightButtonFg: {hex_rgb(accent_focus)};
lightButtonFgOver: {hex_rgb(accent_focus)};

attentionButtonFg: {hex_rgb(neg)};
attentionButtonFgOver: {hex_rgb(neg)};
attentionButtonBgOver: {hex_rgb(mix(bg_win, neg, 0.14))};
attentionButtonBgRipple: {hex_rgb(mix(bg_win, neg, 0.22))};

outlineButtonBg: windowBg;
outlineButtonBgOver: lightButtonBgOver;
outlineButtonOutlineFg: {hex_rgb(accent_focus)};
outlineButtonBgRipple: lightButtonBgRipple;

menuBg: {hex_rgb(bg_win)};
menuBgOver: {hex_rgb(bg_hover)};
menuBgRipple: {hex_rgb(bg_btn_alt)};
menuIconFg: {hex_rgb(fg_muted)};
menuIconFgOver: {hex_rgb(accent_focus)};
menuSubmenuArrowFg: {hex_rgb(fg_muted)};
menuFgDisabled: {hex_rgb(mix(fg_muted, bg_win, 0.45))};
menuSeparatorFg: {hex_rgb(border)};

scrollBarBg: {hex_rgb(fg_muted, "55")};
scrollBarBgOver: {hex_rgb(accent_focus, "88")};
scrollBg: #00000000;
scrollBgOver: #00000018;

dialogsBg: {hex_rgb(bg_win)};
dialogsNameFg: {hex_rgb(fg)};
dialogsChatIconFg: {hex_rgb(accent_focus)};
dialogsDateFg: {hex_rgb(fg_muted)};
dialogsTextFg: {hex_rgb(fg_muted)};
dialogsTextFgService: {hex_rgb(accent_focus)};
dialogsDraftFg: {hex_rgb(neg)};
dialogsVerifiedIconBg: {hex_rgb(accent_focus)};
dialogsVerifiedIconFg: {hex_rgb(accent_fg)};
dialogsSendingIconFg: {hex_rgb(fg_muted)};
dialogsSentIconFg: {hex_rgb(accent_focus)};
dialogsUnreadBg: {hex_rgb(accent)};
dialogsUnreadBgMuted: {hex_rgb(bg_btn_alt)};
dialogsUnreadFg: {hex_rgb(accent_fg)};
dialogsBgOver: {hex_rgb(bg_hover)};
dialogsBgActive: {hex_rgb(bg_active)};
dialogsNameFgActive: {hex_rgb(fg)};
dialogsChatIconFgActive: {hex_rgb(accent_focus)};
dialogsDateFgActive: {hex_rgb(fg)};
dialogsTextFgActive: {hex_rgb(fg)};
dialogsTextFgServiceActive: {hex_rgb(accent_focus)};
dialogsUnreadBgActive: {hex_rgb(accent_focus)};
dialogsUnreadFgActive: {hex_rgb(accent_fg)};
dialogsRippleBg: {hex_rgb(bg_btn_alt)};
dialogsRippleBgActive: {hex_rgb(mix(bg_active, accent_focus, 0.2))};

topBarBg: {hex_rgb(bg_win)};
titleBg: {hex_rgb(bg_deep)};
titleBgActive: {hex_rgb(bg_deep)};
titleShadow: {hex_rgb(border)};
titleFg: {hex_rgb(fg_muted)};
titleFgActive: {hex_rgb(fg)};

historyComposeAreaBg: {hex_rgb(bg_win)};
historyComposeAreaFg: {hex_rgb(fg)};
historyComposeAreaFgService: {hex_rgb(fg_muted)};
historyComposeIconFg: {hex_rgb(fg_muted)};
historyComposeIconFgOver: {hex_rgb(accent_focus)};
historySendIconFg: {hex_rgb(accent_focus)};
historySendIconFgOver: {hex_rgb(fg)};
historyPinnedBg: {hex_rgb(bg_win)};
historyReplyBg: {hex_rgb(bg_win)};
historyReplyIconFg: {hex_rgb(accent_focus)};
historyReplyCancelFg: {hex_rgb(fg_muted)};
historyReplyCancelFgOver: {hex_rgb(fg)};
historyComposeButtonBg: {hex_rgb(bg_win)};
historyComposeButtonBgOver: {hex_rgb(bg_hover)};
historyComposeButtonBgRipple: {hex_rgb(bg_btn_alt)};

historyPeer1NameFg: {hex_rgb(accent_focus)};
historyPeer2NameFg: {hex_rgb(mix(accent_focus, (140, 220, 180), 0.45))};
historyPeer3NameFg: {hex_rgb(mix(accent_focus, (240, 200, 120), 0.45))};
historyPeer4NameFg: {hex_rgb(mix(accent_focus, (130, 190, 250), 0.45))};
historyPeer5NameFg: {hex_rgb(accent_focus)};
historyPeer6NameFg: {hex_rgb(mix(accent_focus, (240, 140, 180), 0.45))};
historyPeer7NameFg: {hex_rgb(mix(accent_focus, (120, 220, 230), 0.45))};

msgInBg: {hex_rgb(msg_in)};
msgInBgSelected: {hex_rgb(msg_in_sel)};
msgOutBg: {hex_rgb(msg_out)};
msgOutBgSelected: {hex_rgb(msg_out_sel)};
msgSelectOverlay: {hex_rgb(accent, "44")};
msgStickerOverlay: {hex_rgb(accent, "55")};
msgInServiceFg: {hex_rgb(accent_focus)};
msgInServiceFgSelected: {hex_rgb(accent_focus)};
msgOutServiceFg: {hex_rgb(accent_focus)};
msgOutServiceFgSelected: {hex_rgb(accent_focus)};
msgInShadow: #00000000;
msgInShadowSelected: #00000000;
msgOutShadow: #00000000;
msgOutShadowSelected: #00000000;
msgInDateFg: {hex_rgb(fg_muted)};
msgInDateFgSelected: {hex_rgb(fg)};
msgOutDateFg: {hex_rgb(mix(fg, fg_muted, 0.35))};
msgOutDateFgSelected: {hex_rgb(fg)};
msgServiceFg: {hex_rgb(fg)};
msgServiceBg: {hex_rgb(bg_deep, "cc")};
msgServiceBgSelected: {hex_rgb(bg_active, "dd")};
msgInReplyBarColor: {hex_rgb(accent_focus)};
msgInReplyBarSelColor: {hex_rgb(accent_focus)};
msgOutReplyBarColor: {hex_rgb(accent_focus)};
msgOutReplyBarSelColor: {hex_rgb(accent_focus)};
msgInMonoFg: {hex_rgb(accent_focus)};
msgOutMonoFg: {hex_rgb(accent_focus)};
msgInBg: {hex_rgb(msg_in)};

historyTextInFg: {hex_rgb(fg)};
historyTextInFgSelected: {hex_rgb(fg)};
historyTextOutFg: {hex_rgb(fg)};
historyTextOutFgSelected: {hex_rgb(fg)};
historyLinkInFg: {hex_rgb(accent_focus)};
historyLinkInFgSelected: {hex_rgb(accent_focus)};
historyLinkOutFg: {hex_rgb(accent_focus)};
historyLinkOutFgSelected: {hex_rgb(accent_focus)};

sideBarBg: {hex_rgb(bg_deep)};
sideBarBgActive: {hex_rgb(bg_active)};
sideBarBgRipple: {hex_rgb(bg_btn_alt)};
sideBarTextFg: {hex_rgb(fg_muted)};
sideBarTextFgActive: {hex_rgb(accent_focus)};
sideBarIconFg: {hex_rgb(fg_muted)};
sideBarIconFgActive: {hex_rgb(accent_focus)};
sideBarBadgeBg: {hex_rgb(accent)};
sideBarBadgeBgMuted: {hex_rgb(bg_btn_alt)};
sideBarBadgeFg: {hex_rgb(accent_fg)};

boxBg: {hex_rgb(bg_win)};
boxTextFg: {hex_rgb(fg)};
boxTitleFg: {hex_rgb(fg)};
boxDividerBg: {hex_rgb(bg_deep)};
boxDividerFg: {hex_rgb(border)};
filterInputActiveBg: {hex_rgb(bg_btn)};
filterInputBorderFg: {hex_rgb(accent_focus)};
"""

    out_dir = os.path.expanduser("~/.local/share/ayugram-material-you")
    os.makedirs(out_dir, exist_ok=True)
    out_zip = os.path.join(out_dir, "MaterialYouDark.tdesktop-theme")
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("colors.tdesktop-theme", theme_text)
    print(f"Generated {out_zip}")


if __name__ == "__main__":
    main()
