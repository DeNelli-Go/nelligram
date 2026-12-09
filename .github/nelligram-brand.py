#!/usr/bin/env python3
"""NelliGram branding pass.

Runs before the Android build and rewrites a few upstream files so the APK
ships as NelliGram with a WhatsApp-style look: app name, teal header, green
accent and bubbles, cream chat background. Every change is a plain text
substitution; the script fails loudly if an anchor is missing so a silent
no-op build is impossible.
"""
import pathlib
import sys

root = pathlib.Path(".").resolve()
changes = []


def patch(relpath, pairs):
    p = root / relpath
    if not p.exists():
        sys.exit(f"missing file: {relpath}")
    text = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            sys.exit(f"anchor not found in {relpath}: {old[:70]}")
        text = text.replace(old, new)
        changes.append(f"{relpath}: {old.strip()[:58]} -> {new.strip()[:58]}")
    p.write_text(text, encoding="utf-8")


# 1. app label
resdir = root / "TMessagesProj_App/src/main/res/values"
resdir.mkdir(parents=True, exist_ok=True)
(resdir / "nelligram.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    "<resources>\n"
    '    <string name="AppName">NelliGram</string>\n'
    '    <string name="AppNameBeta">NelliGram</string>\n'
    "</resources>\n",
    encoding="utf-8",
)
changes.append("TMessagesProj_App/src/main/res/values/nelligram.xml: app label NelliGram")

# 2. colours: WhatsApp palette
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ThemeColors.java",
    [
        ("public static final int TELEGRAM_COLOR = 0xFF229AF0;",
         "public static final int TELEGRAM_COLOR = 0xFF25D366;"),
        ("public static final int TELEGRAM_COLOR_TEXT = 0xFF298ACF;",
         "public static final int TELEGRAM_COLOR_TEXT = 0xFF128C7E;"),
        ("defaultColors[key_actionBarDefault] = 0xffffffff;",
         "defaultColors[key_actionBarDefault] = 0xff075e54;"),
        ("defaultColors[key_actionBarDefaultIcon] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultIcon] = 0xffffffff;"),
        ("defaultColors[key_actionBarDefaultTitle] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultTitle] = 0xffffffff;"),
        ("defaultColors[key_actionBarDefaultSubtitle] = 0xff79817e;",
         "defaultColors[key_actionBarDefaultSubtitle] = 0xffd7ece7;"),
        ("defaultColors[key_actionBarDefaultSearch] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultSearch] = 0xffffffff;"),
        ("defaultColors[key_actionBarDefaultSearchPlaceholder] = 0xff79817e;",
         "defaultColors[key_actionBarDefaultSearchPlaceholder] = 0xb3ffffff;"),
        ("defaultColors[key_actionBarDefaultSelector] = 0x121a1d21;",
         "defaultColors[key_actionBarDefaultSelector] = 0x1affffff;"),
        ("defaultColors[key_chat_outBubble] = 0xffefffde;",
         "defaultColors[key_chat_outBubble] = 0xffdcf8c6;"),
        ("defaultColors[key_chat_outBubbleSelected] = 0xffd9f7c5;",
         "defaultColors[key_chat_outBubbleSelected] = 0xffcdf0b2;"),
        ("defaultColors[key_chat_inBubbleSelected] = 0xffecf7fd;",
         "defaultColors[key_chat_inBubbleSelected] = 0xfff2f2f2;"),
        ("defaultColors[key_chat_outReplyLine] = 0xff6eb969;",
         "defaultColors[key_chat_outReplyLine] = 0xff128c7e;"),
        ("defaultColors[key_chat_inReplyLine] = 0xff599fd8;",
         "defaultColors[key_chat_inReplyLine] = 0xff25d366;"),
        ("defaultColors[key_chat_messagePanelBackground] = 0xffffffff;",
         "defaultColors[key_chat_messagePanelBackground] = 0xfff0f0f0;"),
        ("defaultColors[key_chat_messagePanelIcons] = 0xff8e959b;",
         "defaultColors[key_chat_messagePanelIcons] = 0xff54656f;"),
        ("defaultColors[key_chat_messagePanelCursor] = 0xff54a1db;",
         "defaultColors[key_chat_messagePanelCursor] = 0xff25d366;"),
    ],
)

# 3. chat background: the default accent normally falls back to Telegram's
# wallpaper image; let the accent colours through and paint them cream.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java",
    [
        ("if (firstAccentIsDefault && themeAccent.id == DEFALT_THEME_ACCENT_ID) {",
         "if (false) {"),
        ("0xFFbad89d", "0xFFECE5DD"),
        ("0xFFe2dea7", "0xFFECE5DD"),
    ],
)

# 4. arm64 only: the native build is four times faster and phones are arm64
patch(
    "TMessagesProj_App/build.gradle",
    [
        ('abiFilters "armeabi-v7a", "arm64-v8a", "x86", "x86_64"',
         'abiFilters "arm64-v8a"'),
    ],
)

print("nelligram brand patch applied:")
for c in changes:
    print("  " + c)
