#!/usr/bin/env python3
"""NelliGram branding pass.

Runs before the Android build and rewrites a few upstream files so the APK
ships as NelliGram with a WhatsApp-style look: app name, teal header, green
accent and bubbles, cream chat background, WhatsApp-grey chat list text, and
an N-on-green launcher icon. Every change is a plain text substitution; the
script fails loudly if an anchor is missing so a silent no-op build is
impossible.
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
        ("defaultColors[key_chats_message] = 0xff75787A;",
         "defaultColors[key_chats_message] = 0xff667781;"),
        ("defaultColors[key_chats_date] = 0xff848688;",
         "defaultColors[key_chats_date] = 0xff667781;"),
        ("defaultColors[key_divider] = 0xffd9d9d9;",
         "defaultColors[key_divider] = 0xffededed;"),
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

# 5. launcher icon: green circle, white chat bubble, green N. Drawn as vector
#    drawables so no binary files are needed; the adaptive icon reuses the
#    same shapes over a solid green background.
GREEN = "#25D366"
WHITE = "#FFFFFF"
BUBBLE = (
    "M32,34 H76 A12,12 0 0 1 88,46 V62 A12,12 0 0 1 76,74 H40 L28,84 L30,74 H32 "
    "A12,12 0 0 1 20,62 V46 A12,12 0 0 1 32,34 Z"
)
LETTER_N = [
    "M40,42 h6 v24 h-6 Z",
    "M62,42 h6 v24 h-6 Z",
    "M40,42 L46,42 L68,66 L62,66 Z",
]
CIRCLE = "M0,54 A54,54 0 1 1 108,54 A54,54 0 1 1 0,54 Z"
SQUARE = "M0,0 h108 v108 h-108 Z"

XML_HEAD = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    android:width="108dp"\n'
    '    android:height="108dp"\n'
    '    android:viewportWidth="108"\n'
    '    android:viewportHeight="108">\n'
)
XML_TAIL = "</vector>\n"


def path(fill, data):
    return f'    <path android:fillColor="{fill}" android:pathData="{data}"/>\n'


def bubble_paths(indent):
    body = "".join(path(WHITE, BUBBLE) + "".join(path(GREEN, n) for n in LETTER_N))
    return "".join("    " + line + "\n" for line in body.strip().splitlines())


def vector_full():
    """Legacy icon: green disc with the bubble on top."""
    return XML_HEAD + path(GREEN, CIRCLE) + bubble_paths(0) + XML_TAIL


def vector_background():
    return XML_HEAD + path(GREEN, SQUARE) + XML_TAIL


def vector_foreground():
    """Adaptive foreground: bubble inside the 66% safe zone."""
    inner = bubble_paths(0)
    return (
        XML_HEAD
        + '    <group android:pivotX="54" android:pivotY="54"\n'
        + '        android:scaleX="0.78" android:scaleY="0.78">\n'
        + "".join("    " + line + "\n" for line in inner.strip().splitlines())
        + "    </group>\n"
        + XML_TAIL
    )


def write_res(rel, content):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    changes.append(f"{rel}: wrote {len(content)} bytes")


app_res = "TMessagesProj_App/src/main/res"
write_res(f"{app_res}/mipmap-anydpi/ic_launcher.xml", vector_full())
write_res(f"{app_res}/mipmap-anydpi/ic_launcher_round.xml", vector_full())
write_res(f"{app_res}/drawable/nelligram_icon_bg.xml", vector_background())
write_res(f"{app_res}/drawable/nelligram_icon_fg.xml", vector_foreground())

adaptive = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@drawable/nelligram_icon_bg"/>\n'
    '    <foreground android:drawable="@drawable/nelligram_icon_fg"/>\n'
    "</adaptive-icon>\n"
)
write_res(f"{app_res}/mipmap-anydpi-v26/ic_launcher.xml", adaptive)
write_res(f"{app_res}/mipmap-anydpi-v26/ic_launcher_round.xml", adaptive)

# the default launcher alias inherits the application icon, so set it there
patch(
    "TMessagesProj_App/src/main/AndroidManifest.xml",
    [
        # TMessagesProj/config/debug/AndroidManifest_SDK23.xml already sets
        # @mipmap/ic_launcher as the icon, and the merger rejects two different
        # values. Point at the same names, then override those resources below.
        ('<application android:name="org.telegram.messenger.ApplicationLoaderImpl" tools:replace="name">',
         '<application android:name="org.telegram.messenger.ApplicationLoaderImpl"\n'
         '        android:icon="@mipmap/ic_launcher"\n'
         '        android:roundIcon="@mipmap/ic_launcher_round"\n'
         '        tools:replace="name">'),
    ],
)

# 6. Telegram API credentials from the build environment (repo secrets)
#    Telegram only accepts its own api_id from its own app signature, so a
#    fork must ship its own pair. Values stay in the repo secrets, never here.
import os

api_id = os.environ.get("TELEGRAM_API_ID", "").strip()
api_hash = os.environ.get("TELEGRAM_API_HASH", "").strip()
if api_id and api_hash:
    patch(
        "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java",
        [
            ("public static int APP_ID = 4;",
             "public static int APP_ID = " + api_id + ";"),
            ('public static String APP_HASH = "014b35b6184100b085b0d0572f9b5103";',
             'public static String APP_HASH = "' + api_hash + '";'),
        ],
    )
else:
    print("warning: TELEGRAM_API_ID / TELEGRAM_API_HASH not set, keeping upstream credentials")

print("nelligram brand patch applied:")
for c in changes:
    print("  " + c)
