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
            # idempotent: the tree may already carry this patch (it is committed
            # to the fork), in which case the replacement text is present and
            # there is nothing left to do. Anything else is a real anchor break.
            if new in text:
                changes.append(f"{relpath}: already applied: {new.strip()[:58]}")
                continue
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
    '    <string name="NewsTitle">Updates</string>\n'
    '    <string name="MainTabsContacts">Contacts</string>\n'
    '    <string name="MainTabsChats">Chats</string>\n'
    '    <string name="MainTabsCalls">Calls</string>\n'
    '    <string name="MakeYourFirstCall">No calls yet</string>\n'
    '    <string name="MakeYourFirstCallHint">Your call history will appear here</string>\n'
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
        ("defaultColors[key_actionBarDefaultIcon] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultIcon] = 0xff54656f;"),
        ("defaultColors[key_actionBarDefaultTitle] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultTitle] = 0xff111b21;"),
        ("defaultColors[key_actionBarDefaultSubtitle] = 0xff79817e;",
         "defaultColors[key_actionBarDefaultSubtitle] = 0xff667781;"),
        ("defaultColors[key_actionBarDefaultSearch] = DEFAULT_BLACK_TEXT;",
         "defaultColors[key_actionBarDefaultSearch] = 0xff111b21;"),
        ("defaultColors[key_actionBarDefaultSearchPlaceholder] = 0xff79817e;",
         "defaultColors[key_actionBarDefaultSearchPlaceholder] = 0xff8696a0;"),
        ("defaultColors[key_actionBarDefaultSelector] = 0x121a1d21;",
         "defaultColors[key_actionBarDefaultSelector] = 0x14000000;"),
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

# 6. WhatsApp palettes for every bundled theme. Telegram stores theme
#    colours in assets/*.attheme as key=<signed 32-bit ARGB>, and those values
#    override the Java defaults, so the palette has to be rewritten here.
def _argb(hexval):
    v = int(hexval, 16)
    return v - 2 ** 32 if v >= 2 ** 31 else v


DARK_PALETTE = {
    "actionBarDefault": "0xFF0B1414",
    "actionBarDefaultTitle": "0xFFE9EDEF",
    "actionBarDefaultIcon": "0xFFAEBAC1",
    "actionBarDefaultSubtitle": "0xFF8696A0",
    "actionBarDefaultSearch": "0xFFE9EDEF",
    "actionBarDefaultSearchPlaceholder": "0xFF8696A0",
    "actionBarDefaultSelector": "0x332A3942",
    "windowBackgroundWhite": "0xFF111B21",
    "dialogBackground": "0xFF111B21",
    "dialogBackgroundGray": "0xFF0B141A",
    "chats_name": "0xFFE9EDEF",
    "chats_message": "0xFF8696A0",
    "chats_date": "0xFF8696A0",
    "chats_unreadCounter": "0xFF00A884",
    "chats_unreadCounterText": "0xFFFFFFFF",
    "chats_unreadCounterMuted": "0xFF3B4A54",
    "divider": "0xFF111B21",
    "glass_tabSelected": "0xFF25D366",
    "glass_tabSelectedText": "0xFF25D366",
    "glass_tabUnselected": "0xFF8696A0",
    "actionBarTabActiveText": "0xFF25D366",
    "actionBarTabText": "0xFFE9EDEF",
    "actionBarTabSelector": "0xFF103529",
    "actionBarTabLine": "0x00000000",
    "actionBarTabUnread": "0xFF25D366",
    "chat_wallpaper": "0xFF0B141A",
    "chat_inBubble": "0xFF202C33",
    "chat_outBubble": "0xFF005C4B",
    "chat_inBubbleSelected": "0xFF2A3942",
    "chat_outBubbleSelected": "0xFF025144",
    "chat_messagePanelBackground": "0xFF1F2C34",
    "chat_messagePanelIcons": "0xFF8696A0",
    "chats_actionBackground": "0xFF00A884",
}

LIGHT_PALETTE = {
    "actionBarDefault": "0xFFFFFFFF",
    "actionBarDefaultTitle": "0xFF111B21",
    "actionBarDefaultIcon": "0xFF54656F",
    "actionBarDefaultSubtitle": "0xFF667781",
    "actionBarDefaultSearch": "0xFF111B21",
    "actionBarDefaultSearchPlaceholder": "0xFF8696A0",
    "actionBarDefaultSelector": "0x14000000",
    "windowBackgroundWhite": "0xFFFFFFFF",
    "dialogBackground": "0xFFFFFFFF",
    "dialogBackgroundGray": "0xFFF0F0F0",
    "chats_name": "0xFF111B21",
    "chats_message": "0xFF667781",
    "chats_date": "0xFF667781",
    "chats_unreadCounter": "0xFF25D366",
    "chats_unreadCounterText": "0xFFFFFFFF",
    "chats_unreadCounterMuted": "0xFFBEC3C7",
    "divider": "0xFFFFFFFF",
    "glass_tabSelected": "0xFF25D366",
    "glass_tabSelectedText": "0xFF008069",
    "glass_tabUnselected": "0xFF54656F",
    "actionBarTabActiveText": "0xFF008069",
    "actionBarTabText": "0xFF111B21",
    "actionBarTabSelector": "0xFFD9FDD3",
    "actionBarTabLine": "0x00000000",
    "actionBarTabUnread": "0xFF25D366",
    "chat_wallpaper": "0xFFECE5DD",
    "chat_inBubble": "0xFFFFFFFF",
    "chat_outBubble": "0xFFDCF8C6",
    "chat_inBubbleSelected": "0xFFF2F2F2",
    "chat_outBubbleSelected": "0xFFCDF0B2",
    "chat_messagePanelBackground": "0xFFF0F0F0",
    "chat_messagePanelIcons": "0xFF54656F",
    "chats_actionBackground": "0xFF25D366",
}


import colorsys


def _retint_blue(value, hue_target, value_cap):
    """Turn one signed ARGB into the WhatsApp accent family if it is a blue.

    Telegram keeps roughly 170 blue accent colours (links, tab pills, checks,
    switches, badges) beyond the few keys listed above. Rewriting them by hand
    is a losing game, so any colour that is clearly blue keeps its alpha and
    its relative brightness but moves to the WhatsApp hue, with saturation
    nudged up and brightness capped at the WhatsApp accent's own brightness.
    That lands bright blues on #00A884 and leaves muted backgrounds muted.
    """
    unsigned = value & 0xFFFFFFFF
    alpha = (unsigned >> 24) & 0xFF
    r = (unsigned >> 16) & 0xFF
    g = (unsigned >> 8) & 0xFF
    b = unsigned & 0xFF
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    deg = h * 360.0
    if not (185.0 <= deg <= 255.0) or s < 0.18 or v < 0.12:
        return value, False
    ns = min(1.0, s * 1.35)
    nv = min(v, value_cap)
    nr, ng, nb = colorsys.hsv_to_rgb(hue_target / 360.0, ns, nv)
    rgb = (int(round(nr * 255)) << 16) | (int(round(ng * 255)) << 8) | int(round(nb * 255))
    new = ((alpha << 24) | rgb) & 0xFFFFFFFF
    if new >= 2 ** 31:
        new -= 2 ** 32
    return new, True


def patch_attheme(relpath, palette, hue_target, value_cap):
    p = root / relpath
    if not p.exists():
        sys.exit(f"missing theme asset: {relpath}")
    wanted = {k: _argb(v) for k, v in palette.items()}
    out, seen, retinted = [], set(), 0
    for line in p.read_text(encoding="utf-8").splitlines():
        key = line.split("=", 1)[0].strip() if "=" in line else None
        if key in wanted:
            out.append(f"{key}={wanted[key]}")
            seen.add(key)
        elif key is not None:
            raw = line.split("=", 1)[1].strip()
            try:
                value = int(raw)
            except ValueError:
                out.append(line)
                continue
            new, changed = _retint_blue(value, hue_target, value_cap)
            retinted += 1 if changed else 0
            out.append(f"{key}={new}" if changed else line)
        else:
            out.append(line)
    for k, v in wanted.items():
        if k not in seen:
            out.append(f"{k}={v}")
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    changes.append(f"{relpath}: WhatsApp palette, {len(wanted)} keys, {retinted} blue accents moved to WhatsApp green")


for asset in ("bluebubbles.attheme", "day.attheme", "arctic.attheme"):
    patch_attheme(f"TMessagesProj/src/main/assets/{asset}", LIGHT_PALETTE, 168.0, 0.66)
for asset in ("darkblue.attheme", "night.attheme"):
    patch_attheme(f"TMessagesProj/src/main/assets/{asset}", DARK_PALETTE, 168.0, 0.66)

# 7. app name in every locale, so the chat list header stops saying Telegram
import re

named = 0
for strings in sorted((root / "TMessagesProj/src/main/res").glob("values*/strings.xml")):
    text = strings.read_text(encoding="utf-8")
    new_text = re.sub(r'(<string name="AppName">)[^<]*(</string>)', r"\1NelliGram\2", text)
    if new_text != text:
        strings.write_text(new_text, encoding="utf-8")
        named += 1
changes.append(f"app name NelliGram in {named} locale strings files")

# 8. chat list header: Telegram draws its name as a wordmark image over the
#    title text (DialogsActivity spans R.drawable.telegram_logo_2 across the
#    whole AppName string), so changing the string alone changes nothing on
#    screen. Drop the image span and the title shows the app name as text.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ('                SpannableStringBuilder ssb = new SpannableStringBuilder(getString(R.string.AppName));\n'
         '                ssb.setSpan(new ImageSpan(logoDrawable), 0, ssb.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);\n'
         '                actionBar.setTitle(ssb, statusDrawable);',
         '                actionBar.setTitle("NelliGram", statusDrawable);'),
    ],
)
changes.append("DialogsActivity: header shows the app name as text instead of the Telegram wordmark")

# 14. build 33: the whole app goes dark, the WhatsApp search placeholder, Yesterday in
#     the chat list, and the white square chat button's icon.
_skip_keys = set("""
key_actionBarDefaultIcon key_actionBarDefaultSearchPlaceholder key_actionBarDefaultSearch
key_actionBarDefaultSelector key_actionBarDefaultSubtitle key_actionBarDefaultTitle
key_chat_inBubbleSelected key_chat_inReplyLine key_chat_messagePanelBackground
key_chat_messagePanelCursor key_chat_messagePanelIcons key_chat_outBubbleSelected
key_chat_outBubble key_chat_outReplyLine key_chats_date key_chats_message key_divider
""".split())


_draw = root / "TMessagesProj/src/main/res/drawable/nelligram_chat_fab.xml"
_draw.parent.mkdir(parents=True, exist_ok=True)
_draw.write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    android:width="26dp"\n'
    '    android:height="26dp"\n'
    '    android:viewportWidth="24"\n'
    '    android:viewportHeight="24">\n'
    '    <path\n'
    '        android:fillColor="#FF111B21"\n'
    '        android:pathData="M12,2.6C6.5,2.6 2,6.3 2,10.9c0,2.3 1.2,4.4 3,5.9l-0.8,4.4 4.7,-2.3c1,0.3 2.1,0.4 3.1,0.4 5.5,0 10,-3.7 10,-8.3S17.5,2.6 12,2.6z" />\n'
    '</vector>\n',
    encoding="utf-8",
)
changes.append("drawable: white square chat button icon")

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java",
    [
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        final String hint = getString(topics ? R.string.SearchTopics : R.string.SearchChats);",
         "        final String hint = topics ? getString(R.string.SearchTopics) : \"Search or group chats\";"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/messenger/LocaleController.java",
    [
        ("                int dayDiff = dateDay - day;\n"
         "                if (dayDiff == 0 || dayDiff == -1 && System.currentTimeMillis() - date < 60 * 60 * 8 * 1000) {",
         "                int dayDiff = dateDay - day;\n"
         "                if (dayDiff == -1) {\n"
         "                    return \"Yesterday\";\n"
         "                }\n"
         "                if (dayDiff == 0 || dayDiff == -1 && System.currentTimeMillis() - date < 60 * 60 * 8 * 1000) {"),
    ],
)

# 9. build number: every build gets a higher versionCode, so installing a new
#    apk is always an upgrade and never a same-version reinstall.
import os

build_no = 0
for _key in ("NELLI_BUILD", "GITHUB_RUN_NUMBER"):
    try:
        _v = (os.environ.get(_key) or "").strip()
        if _v:
            build_no = int(_v)
            break
    except ValueError:
        pass

if build_no > 0:
    patch(
        "TMessagesProj_App/build.gradle",
        [
            ("defaultConfig.versionCode = Integer.parseInt(APP_VERSION_CODE)",
             "defaultConfig.versionCode = " + str(74219 + build_no)),
        ],
    )
    changes.append(f"versionCode {74219 + build_no} (upstream 74219 + build {build_no})")

# 10. in-app updates: a Settings row that asks GitHub for the newest release,
#     downloads the apk and hands it to the system installer, so he never has
#     to pull an apk through WhatsApp again.
UPDATE_JAVA = '''package org.telegram.ui;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.widget.Toast;

import androidx.core.content.FileProvider;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;

public class NelliGramUpdate {

    public static final int VERSION_BASE = 74219;
    public static final int BUILD = __BUILD__;

    private static final String RELEASES_API = "https://api.github.com/repos/DeNelli-Go/nelligram/releases?per_page=30";
    private static final String APK_NAME = "nelligram-update.apk";
    static final int INSTALL_PERMISSION_REQUEST = 0x4E47;
    private static final String PREFS = "nelligram_update";
    private static volatile boolean busy;
    private static volatile boolean downloading;

    private static SharedPreferences pending(Activity activity) {
        return activity.getSharedPreferences(PREFS, Activity.MODE_PRIVATE);
    }

    private static File apkFile(Activity activity) {
        return new File(new File(activity.getFilesDir(), "cache"), APK_NAME);
    }

    static boolean handleInstallPermissionResult(Activity activity, int requestCode) {
        if (requestCode != INSTALL_PERMISSION_REQUEST) {
            return false;
        }
        if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
            Toast.makeText(activity, "Install permission was not granted. The verified download is saved for when you retry.", Toast.LENGTH_LONG).show();
        } else {
            resumePending(activity);
        }
        return true;
    }

    static void onHostResumed(Activity activity) {
        if (Build.VERSION.SDK_INT >= 26 && activity.getPackageManager().canRequestPackageInstalls()) {
            resumePending(activity);
        }
    }

    private static boolean resumePending(Activity activity) {
        final SharedPreferences prefs = pending(activity);
        final String hash = prefs.getString("sha256", null);
        if (hash == null) {
            return false;
        }
        if (downloading) {
            return true;
        }
        final File apk = apkFile(activity);
        if (!apk.isFile()) {
            prefs.edit().clear().apply();
            return false;
        }
        final long size = prefs.getLong("size", 0);
        downloading = true;
        new Thread(() -> {
            final String error = verify(activity, apk, hash, size);
            activity.runOnUiThread(() -> {
                downloading = false;
                if (error != null) {
                    prefs.edit().clear().apply();
                    apk.delete();
                    Toast.makeText(activity, "Update cancelled: " + error, Toast.LENGTH_LONG).show();
                    return;
                }
                install(activity, apk);
            });
        }, "NelliGramUpdateResume").start();
        return true;
    }

    // The afat build plugin maps the base code to base * 10 + 9 in the APK manifest.
    private static long releaseVersionCode(int tagNumber) {
        return ((long) VERSION_BASE + tagNumber) * 10L + 9;
    }

    private static long versionCode(PackageInfo info) {
        return Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
    }

    public static void check(final Activity activity, final boolean manual) {
        if (activity == null || busy || downloading || resumePending(activity)) {
            return;
        }
        busy = true;
        if (manual) {
            Toast.makeText(activity, "Checking for updates...", Toast.LENGTH_SHORT).show();
        }
        new Thread(new Runnable() {
            @Override
            public void run() {
                int latest = -1;
                String apkUrl = null;
                long apkSize = 0;
                String shaUrl = null;
                String error = null;
                long installedCode = 0;
                try {
                    installedCode = versionCode(activity.getPackageManager().getPackageInfo(activity.getPackageName(), 0));
                    JSONArray releases = new JSONArray(httpGet(RELEASES_API));
                    JSONObject newest = null;
                    for (int r = 0; r < releases.length(); r++) {
                        JSONObject rel = releases.getJSONObject(r);
                        String tag = rel.optString("tag_name", "");
                        if (!tag.startsWith("apk-")) {
                            continue;
                        }
                        int n;
                        try {
                            n = Integer.parseInt(tag.substring(4).trim());
                        } catch (Exception ignore) {
                            continue;
                        }
                        if (n > latest) {
                            latest = n;
                            newest = rel;
                        }
                    }
                    JSONArray assets = newest == null ? null : newest.optJSONArray("assets");
                    if (assets != null) {
                        for (int i = 0; i < assets.length(); i++) {
                            JSONObject a = assets.getJSONObject(i);
                            String name = a.optString("name", "").toLowerCase();
                            if (apkUrl == null && name.equals("nelligram.apk")) {
                                apkUrl = a.optString("browser_download_url", null);
                                apkSize = a.optLong("size", 0);
                            } else if (name.equals("nelligram.apk.sha256")) {
                                shaUrl = a.optString("browser_download_url", null);
                            }
                        }
                    }
                    if (latest < 0) {
                        error = "Could not read the newest build number from GitHub.";
                    }
                } catch (Throwable e) {
                    error = "Could not reach GitHub: " + e.getMessage();
                }
                final int fLatest = latest;
                final long fInstalledCode = installedCode;
                final String fUrl = apkUrl;
                final long fSize = apkSize;
                final String fSha = shaUrl;
                final String fError = error;
                activity.runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        busy = false;
                        if (fError != null) {
                            if (manual) {
                                Toast.makeText(activity, fError, Toast.LENGTH_LONG).show();
                            }
                            return;
                        }
                        if (fUrl == null || releaseVersionCode(fLatest) <= fInstalledCode) {
                            if (manual) {
                                Toast.makeText(activity, "NelliGram is up to date (versionCode " + fInstalledCode + ").", Toast.LENGTH_LONG).show();
                            }
                            return;
                        }
                        showDialog(activity, fLatest, fInstalledCode, fUrl, fSize, fSha);
                    }
                });
            }
        }, "NelliGramUpdateCheck").start();
    }

    private static void showDialog(final Activity activity, int latest, long installedCode, final String url, long size, final String shaUrl) {
        String sizeText = size > 0 ? (size / (1024 * 1024)) + " MB" : "size unknown";
        try {
            new AlertDialog.Builder(activity)
                    .setTitle("Update available")
                    .setMessage("Version " + releaseVersionCode(latest) + " is ready. Your installed build is " + installedCode + ".\\n\\nDownload it now? (" + sizeText + ")")
                    .setPositiveButton("Download", (dialog, which) -> download(activity, url, shaUrl, size))
                    .setNegativeButton("Later", null)
                    .show();
        } catch (Throwable ignore) {
        }
    }

    private static void download(final Activity activity, final String url, final String shaUrl, final long size) {
        if (downloading) {
            return;
        }
        downloading = true;
        Toast.makeText(activity, "Downloading update...", Toast.LENGTH_SHORT).show();
        new Thread(new Runnable() {
            @Override
            public void run() {
                final File dir = new File(activity.getFilesDir(), "cache");
                dir.mkdirs();
                final File out = apkFile(activity);
                String error = null;
                try {
                    String expected = shaUrl == null ? null : httpGet(shaUrl).trim();
                    if (expected != null) {
                        int sp = expected.indexOf(' ');
                        if (sp > 0) {
                            expected = expected.substring(0, sp);
                        }
                        expected = expected.trim();
                    }
                    for (int attempt = 1; attempt <= 2; attempt++) {
                        downloadTo(url, out);
                        error = verify(activity, out, expected, size);
                        if (error == null || (error.indexOf("stopped early") < 0 && error.indexOf("does not match") < 0)) {
                            break;
                        }
                    }
                    if (error == null && !pending(activity).edit().putString("sha256", expected).putLong("size", size).commit()) {
                        error = "the verified download could not be saved.";
                    }
                } catch (Throwable e) {
                    error = e.getMessage() == null ? "download failed" : e.getMessage();
                }
                final String fError = error;
                activity.runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        downloading = false;
                        if (fError != null) {
                            pending(activity).edit().clear().apply();
                            try {
                                out.delete();
                            } catch (Throwable ignore) {
                            }
                            Toast.makeText(activity, "Update cancelled: " + fError, Toast.LENGTH_LONG).show();
                            return;
                        }
                        install(activity, out);
                    }
                });
            }
        }, "NelliGramUpdateDownload").start();
    }

    private static void install(Activity activity, File apk) {
        try {
            if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
                Toast.makeText(activity, "Allow NelliGram to install updates, then press Back to continue.", Toast.LENGTH_LONG).show();
                Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + activity.getPackageName()));
                activity.startActivityForResult(settings, INSTALL_PERMISSION_REQUEST);
                return;
            }
            Uri uri = FileProvider.getUriForFile(activity, activity.getPackageName() + ".provider", apk);
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, "application/vnd.android.package-archive");
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            activity.startActivity(intent);
            pending(activity).edit().clear().apply();
        } catch (Throwable e) {
            Toast.makeText(activity, "Could not start the installer: " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }

    private static void downloadTo(String url, File out) throws Exception {
        HttpURLConnection c = open(url);
        c.setRequestProperty("Accept", "application/octet-stream");
        InputStream in = c.getInputStream();
        FileOutputStream fos = new FileOutputStream(out);
        try {
            byte[] buf = new byte[64 * 1024];
            int r;
            while ((r = in.read(buf)) > 0) {
                fos.write(buf, 0, r);
            }
        } finally {
            try {
                fos.close();
            } catch (Throwable ignore) {
            }
            try {
                in.close();
            } catch (Throwable ignore) {
            }
            c.disconnect();
        }
    }

    private static String verify(Activity activity, File apk, String expectedSha, long expectedSize) {
        if (!apk.exists() || apk.length() == 0) {
            return "the download is empty.";
        }
        if (expectedSize > 0 && apk.length() != expectedSize) {
            return "the download stopped early (" + (apk.length() / 1048576) + " MB of " + (expectedSize / 1048576) + " MB). Try again on Wi-Fi.";
        }
        String actual = sha256(apk);
        if (actual == null) {
            return "the downloaded file could not be read.";
        }
        if (expectedSha == null || expectedSha.length() != 64) {
            return "the release does not publish a checksum for this build.";
        }
        if (!actual.equalsIgnoreCase(expectedSha)) {
            return "the download does not match the published checksum.";
        }
        PackageManager pm = activity.getPackageManager();
        PackageInfo archive;
        try {
            archive = pm.getPackageArchiveInfo(apk.getAbsolutePath(), PackageManager.GET_SIGNATURES);
        } catch (Throwable e) {
            archive = null;
        }
        if (archive == null) {
            return "the downloaded file is not a readable app package.";
        }
        if (!activity.getPackageName().equals(archive.packageName)) {
            return "the downloaded app is not NelliGram.";
        }
        PackageInfo installed;
        try {
            installed = pm.getPackageInfo(activity.getPackageName(), PackageManager.GET_SIGNATURES);
        } catch (Throwable e) {
            return "the installed app's signature could not be read.";
        }
        String archiveCert = certHash(archive);
        String installedCert = certHash(installed);
        if (archiveCert == null || installedCert == null) {
            return "the signing certificate could not be read.";
        }
        if (!archiveCert.equals(installedCert)) {
            return "the update is signed with a different key than the installed app.";
        }
        if (versionCode(archive) <= versionCode(installed)) {
            return "the downloaded build is not newer than the installed one.";
        }
        return null;
    }

    private static String certHash(PackageInfo info) {
        try {
            if (info.signatures == null || info.signatures.length == 0) {
                return null;
            }
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            return hex(md.digest(info.signatures[0].toByteArray()));
        } catch (Throwable e) {
            return null;
        }
    }

    private static String sha256(File file) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            FileInputStream in = new FileInputStream(file);
            byte[] buf = new byte[64 * 1024];
            int r;
            while ((r = in.read(buf)) > 0) {
                md.update(buf, 0, r);
            }
            in.close();
            return hex(md.digest());
        } catch (Throwable e) {
            return null;
        }
    }

    private static String hex(byte[] bytes) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < bytes.length; i++) {
            sb.append(String.format("%02x", bytes[i] & 0xff));
        }
        return sb.toString();
    }

    private static HttpURLConnection open(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(20000);
        c.setReadTimeout(30000);
        c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", "NelliGram");
        c.setRequestProperty("Accept", "application/vnd.github+json");
        return c;
    }

    private static String httpGet(String url) throws Exception {
        HttpURLConnection c = open(url);
        StringBuilder sb = new StringBuilder();
        try {
            BufferedReader reader = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"));
            String line;
            while ((line = reader.readLine()) != null) {
                sb.append(line);
            }
            reader.close();
        } finally {
            c.disconnect();
        }
        return sb.toString();
    }
}
'''

write_res(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdate.java",
    UPDATE_JAVA.replace("__BUILD__", str(74219 + build_no if build_no > 0 else 0)),
)

patch(
    "TMessagesProj_App/src/main/AndroidManifest.xml",
    [
        ('    android:installLocation="auto">',
         '    android:installLocation="auto">\n\n'
         '    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />'),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/SettingsActivity.java",
    [
        ('        items.add(SettingCell.Factory.of(19, IconBackgroundColors.GREEN.top, IconBackgroundColors.GREEN.bottom, R.drawable.settings_policy, getString(R.string.PrivacyPolicy)));',
         '        items.add(SettingCell.Factory.of(19, IconBackgroundColors.GREEN.top, IconBackgroundColors.GREEN.bottom, R.drawable.settings_policy, getString(R.string.PrivacyPolicy)));\n'
         '        items.add(SettingCell.Factory.of(1001, IconBackgroundColors.GREEN.top, IconBackgroundColors.GREEN.bottom, R.drawable.settings_features, "Check for updates"));'),
        ('        switch (item.id) {\n            case 1:',
         '        switch (item.id) {\n'
         '            case 1001:\n'
         '                NelliGramUpdate.check(getParentActivity(), true);\n'
         '                break;\n'
         '            case 1:'),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java",
    [
        ('        if (GramWalletStorageAuth.onActivityResult(this, requestCode, resultCode)) return;',
         '        if (NelliGramUpdate.handleInstallPermissionResult(this, requestCode)) return;\n'
         '        if (GramWalletStorageAuth.onActivityResult(this, requestCode, resultCode)) return;'),
        ('    protected void onResume() {\n        super.onResume();\n        WidgetMedia.onAppPaused(false);',
         '    protected void onResume() {\n        super.onResume();\n        NelliGramUpdate.onHostResumed(this);\n        WidgetMedia.onAppPaused(false);'),
    ],
)

changes.append("Updater: continue with the saved and re-verified APK after the install permission prompt")

# 11. Telegram API credentials from the build environment (repo secrets)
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

# 12. WhatsApp layout: search pill, chip colours and a flat four-item bar.
#     Telegram draws all of this in Java (there is no layout XML for the chat
#     list), so these are source substitutions: the chat list hint becomes the
#     AI placeholder, the folder tabs take the WhatsApp chip colours from the
#     palette above, the row separators disappear (divider now equals the list
#     background), and the floating glass bar becomes a flat full-width bar of
#     four tabs with the Profile tab hidden and Settings kept in the three-dot
#     menu so nothing becomes unreachable.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    public static final int MAIN_TABS_MARGIN = 8;",
         "    public static final int MAIN_TABS_MARGIN = 0;"),
        ("        if (getMessagesController().callsTabShown()) {\n"
         "            io.add(R.drawable.msg_settings_old, getString(R.string.Settings), () -> {",
         "        if (true) {\n"
         "            io.add(R.drawable.msg_settings_old, getString(R.string.Settings), () -> {"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/FragmentSearchField.java",
    [
        ("        drawable.setRadius(dp(20));",
         "        drawable.setRadius(dp(24));"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("        tabsView.setMaxWidth(dp(328 + DialogsActivity.MAIN_TABS_MARGIN * 2));",
         "        tabsView.setMaxWidth(Integer.MAX_VALUE);"),
        ("        tabsView.setPadding(dp(DialogsActivity.MAIN_TABS_MARGIN + 4), dp(DialogsActivity.MAIN_TABS_MARGIN + 4), dp(DialogsActivity.MAIN_TABS_MARGIN + 4), dp(DialogsActivity.MAIN_TABS_MARGIN + 4));",
         "        tabsView.setPadding(0, 0, 0, 0);"),
        ("        tabsViewBackground.setPadding(dp(DialogsActivity.MAIN_TABS_MARGIN - 0.334f));",
         "        tabsViewBackground.setPadding(0);"),
        ("        tabsViewWrapper.addView(tabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, DialogsActivity.MAIN_TABS_HEIGHT_WITH_MARGINS, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL));",
         "        tabsViewWrapper.addView(tabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, DialogsActivity.MAIN_TABS_HEIGHT, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL));"),
        ("        checkUi_optionalTabsVisible(false);",
         "        checkUi_optionalTabsVisible(false);\n"
         "        tabsView.setViewVisible(tabs[INDEX_PROFILE], false, false);"),
        ("        tabsViewBackground.setRadius(dp(DialogsActivity.MAIN_TABS_HEIGHT / 2f));",
         "        tabsViewBackground.setRadius(0);"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/glass/GlassTabView.java",
    [
        ("            paintCounterBackground.setColor(Theme.multAlpha(colorSelected, 0.09f * alpha));\n"
         "            tmpRectF.set(0, 0, viewWidth, getHeight());\n"
         "            final float r = Math.min(tmpRectF.width(), tmpRectF.height()) / 2f;",
         "            paintCounterBackground.setColor(Theme.multAlpha(0xff25d366, alpha));\n"
         "            final float nelliPillW = Math.min(viewWidth, dpf2(56));\n"
         "            final float nelliPillH = dpf2(30);\n"
         "            tmpRectF.set((viewWidth - nelliPillW) / 2f, dpf2(1), (viewWidth + nelliPillW) / 2f, dpf2(1) + nelliPillH);\n"
         "            final float r = nelliPillH / 2f;"),
    ],
)

changes.append("chat list: WhatsApp pill placeholder, flat rows, chip colours, flat four-tab bottom bar")

UPDATES_JAVA = r"""
package org.telegram.ui;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.telegram.messenger.AndroidUtilities;
import org.telegram.messenger.ChatObject;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.NotificationCenter;
import org.telegram.messenger.R;
import org.telegram.messenger.Utilities;
import org.telegram.tgnet.TLRPC;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.Components.UItem;
import org.telegram.ui.Components.UniversalAdapter;
import org.telegram.ui.Components.UniversalFragment;

import org.telegram.messenger.DialogObject;
import org.telegram.messenger.LocaleController;
import org.telegram.messenger.UserConfig;
import org.telegram.messenger.UserObject;
import org.telegram.tgnet.tl.TL_stories;
import org.telegram.ui.Components.AvatarDrawable;
import org.telegram.ui.Components.BackupImageView;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Stories.StoriesController;
import org.telegram.ui.Stories.StoriesListPlaceProvider;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.ManageChatUserCell;
import org.telegram.ui.Components.RecyclerListView;
import org.telegram.ui.Components.UniversalRecyclerView;

import java.util.ArrayList;
import java.util.Collections;

/**
 * NelliGram: the Updates tab, the way WhatsApp has one - the channels the user follows,
 * newest first, each one opening the channel. Channels are the broadcast channels of the
 * dialogs list: a channel is a chat with a negative dialog id that is not a megagroup.
 */
public class NelliGramUpdatesActivity extends UniversalFragment implements NotificationCenter.NotificationCenterDelegate, MainTabsActivity.TabFragmentDelegate {

    @Override
    public void onParentScrollToTop() {
        if (listView != null) listView.smoothScrollToPosition(0);
    }

    /** NelliGram: the Updates page hands horizontal drags back to the tab pager. */
    @Override
    public boolean canParentTabsSlide(android.view.MotionEvent ev, boolean forward) {
        return true;
    }

    private final ArrayList<Long> channels = new ArrayList<>();
    public NelliGramUpdatesActivity() {
        super();
        android.os.Bundle args = new android.os.Bundle();
        args.putBoolean("hasMainTabs", true);
        arguments = args;
    }

    @Override
    public boolean onFragmentCreate() {
        final NotificationCenter center = NotificationCenter.getInstance(currentAccount);
        center.addObserver(this, NotificationCenter.dialogsNeedReload);
        center.addObserver(this, NotificationCenter.updateInterfaces);
        center.addObserver(this, NotificationCenter.storiesUpdated);
        reloadChannels();
        return super.onFragmentCreate();
    }

    @Override
    public void onFragmentDestroy() {
        final NotificationCenter center = NotificationCenter.getInstance(currentAccount);
        center.removeObserver(this, NotificationCenter.dialogsNeedReload);
        center.removeObserver(this, NotificationCenter.updateInterfaces);
        center.removeObserver(this, NotificationCenter.storiesUpdated);
        super.onFragmentDestroy();
    }

    @Override
    public void didReceivedNotification(int id, int account, Object... args) {
        if (id == NotificationCenter.dialogsNeedReload || id == NotificationCenter.updateInterfaces || id == NotificationCenter.storiesUpdated) {
            reloadChannels();
            if (listView != null && listView.adapter != null) {
                listView.adapter.update(true);
            }
        }
    }

    private void reloadChannels() {
        channels.clear();
        try {
            final MessagesController controller = getMessagesController();
            final ArrayList<TLRPC.Dialog> dialogs = controller.getDialogs(0);
            if (dialogs != null) {
                for (int a = 0; a < dialogs.size(); a++) {
                    final TLRPC.Dialog dialog = dialogs.get(a);
                    if (dialog == null || dialog.id >= 0 || dialog.folder_id == 1) {
                        continue;
                    }
                    final TLRPC.Chat chat = controller.getChat(-dialog.id);
                    if (chat == null || !ChatObject.isChannel(chat) || chat.megagroup) {
                        continue;
                    }
                    channels.add(-dialog.id);
                }
            }
            // getDialogs(0) already comes newest first, so the order is kept as it is
        } catch (Throwable ignore) {
        }
    }

    @Override
    public View createView(Context context) {
        final View view = super.createView(context);
        // a page of the main tabs has no back arrow and nothing to go back to
        if (actionBar != null) {
            actionBar.setBackButtonDrawable(null);
            actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
                @Override
                public void onItemClick(int id) {
                }
            });
        }
        // NelliGram: the tab pages are drawn from the top of the page area and the action bar
        // is painted over them. This page has no header of its own to push the list down, so
        // its first rows sat behind the title. Measure the real overlap once laid out and inset
        // the list by exactly that, so no constant has to be guessed.
        if (listView != null) {
            listView.post(() -> {
                if (listView == null || actionBar == null) {
                    return;
                }
                final int[] listPos = new int[2];
                final int[] barPos = new int[2];
                listView.getLocationOnScreen(listPos);
                actionBar.getLocationOnScreen(barPos);
                final int overlap = (barPos[1] + actionBar.getHeight()) - listPos[1];
                if (overlap > 0) {
                    listView.setPadding(listView.getPaddingLeft(), overlap, listView.getPaddingRight(), listView.getPaddingBottom());
                    listView.setClipToPadding(false);
                }
            });
        }
        return view;
    }

    @Override
    protected CharSequence getTitle() {
        // NelliGram: the header names the installed build, so this screen always answers
        // "which apk is this" without anyone having to guess.
        final int b = buildNo();
        return b > 0 ? "Updates b" + b : "Updates";
    }

    /** NelliGram: the installed build number, read from the package, never baked in. */
    private int buildNo() {
        try {
            final android.content.Context ctx = getContext() != null ? getContext() : org.telegram.messenger.ApplicationLoader.applicationContext;
            final android.content.pm.PackageInfo info = ctx.getPackageManager().getPackageInfo(ctx.getPackageName(), 0);
            final int code = (int) (android.os.Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode);
            // the afat flavor appends its own last digit (TelegramBuildAppPlugin), so the
            // apk code is (74219 + build) * 10 + 9 and the build is the code without it
            return (code / 10) - 74219;
        } catch (Throwable ignore) {
            return -1;
        }
    }

    @Override
    protected void fillItems(ArrayList<UItem> items, UniversalAdapter adapter) {
        items.add(StoriesStrip.of(this));
        if (channels.isEmpty()) {
            items.add(UItem.asButton(-1, "No channels yet").setEnabled(false));
        } else {
            for (int a = 0; a < channels.size(); a++) {
                items.add(ChannelRow.of(channels.get(a)));
            }
        }
    }

    @Override
    protected void onClick(UItem item, View view, int position, float x, float y) {
        if (item.dialogId != 0) {
            openChannel(item.dialogId);
        }
    }

    @Override
    protected boolean onLongClick(UItem item, View view, int position, float x, float y) {
        return false;
    }

    /** the WhatsApp status strip: my status first, then everyone with a story */
    public static class StoriesStrip extends UItem.UItemFactory<HorizontalScrollView> {
        static {
            setup(new StoriesStrip());
        }

        @Override
        public HorizontalScrollView createView(Context context, RecyclerListView listView, int currentAccount, int classGuid, Theme.ResourcesProvider resourcesProvider) {
            final HorizontalScrollView scroll = new HorizontalScrollView(context);
            scroll.setHorizontalScrollBarEnabled(false);
            scroll.setClipToPadding(false);
            final LinearLayout row = new LinearLayout(context);
            row.setOrientation(LinearLayout.HORIZONTAL);
            scroll.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, AndroidUtilities.dp(96)));
            return scroll;
        }

        @Override
        public void bindView(View view, UItem item, boolean divider, UniversalAdapter adapter, UniversalRecyclerView listView) {
            final HorizontalScrollView scroll = (HorizontalScrollView) view;
            if (scroll.getChildCount() == 0 || !(scroll.getChildAt(0) instanceof LinearLayout)) {
                return;
            }
            final LinearLayout row = (LinearLayout) scroll.getChildAt(0);
            row.removeAllViews();
            if (item.object instanceof NelliGramUpdatesActivity) {
                ((NelliGramUpdatesActivity) item.object).fillStories(row);
            }
        }

        public static UItem of(NelliGramUpdatesActivity fragment) {
            final UItem item = UItem.ofFactory(StoriesStrip.class);
            item.object = fragment;
            return item;
        }

        @Override
        public boolean isClickable() {
            return false;
        }

        @Override
        public boolean equals(UItem a, UItem b) {
            return true;
        }

        @Override
        public boolean contentsEquals(UItem a, UItem b) {
            return false;
        }
    }

    /** one status bubble: ring, avatar, name */
    private void fillStories(LinearLayout row) {
        try {
            final StoriesController stories = getMessagesController().getStoriesController();
            final TLRPC.User self = UserConfig.getInstance(currentAccount).getCurrentUser();
            addBubble(row, self != null ? self.id : 0, self, "My status", self != null && stories.hasSelfStories());
            final ArrayList<TL_stories.PeerStories> peers = stories.getDialogListStories();
            if (peers == null) {
                return;
            }
            for (int a = 0; a < peers.size(); a++) {
                final TL_stories.PeerStories peerStories = peers.get(a);
                if (peerStories == null || peerStories.peer == null) {
                    continue;
                }
                final long dialogId = DialogObject.getPeerDialogId(peerStories.peer);
                if (dialogId == 0 || (self != null && dialogId == self.id) || !stories.hasStories(dialogId)) {
                    continue;
                }
                final TLRPC.User user = getMessagesController().getUser(dialogId);
                final TLRPC.Chat chat = user == null ? getMessagesController().getChat(-dialogId) : null;
                final CharSequence name = user != null ? UserObject.getFirstName(user) : (chat != null ? chat.title : "");
                addBubble(row, dialogId, user != null ? user : chat, name, stories.hasUnreadStories(dialogId));
            }
        } catch (Throwable ignore) {
        }
    }

    private void addBubble(LinearLayout row, long dialogId, Object peerObject, CharSequence name, boolean unread) {
        final FrameLayout bubble = new FrameLayout(getContext());
        final LinearLayout.LayoutParams bubbleParams = new LinearLayout.LayoutParams(AndroidUtilities.dp(76), AndroidUtilities.dp(96));
        bubble.setLayoutParams(bubbleParams);

        final FrameLayout ring = new FrameLayout(getContext());
        final GradientDrawable ringDrawable = new GradientDrawable();
        ringDrawable.setShape(GradientDrawable.OVAL);
        ringDrawable.setColor(0x00000000);
        ringDrawable.setStroke(AndroidUtilities.dp(2.5f), unread ? 0xFF25D366 : 0xFFBEC3C7);
        ring.setBackground(ringDrawable);
        bubble.addView(ring, LayoutHelper.createFrame(64, 64, Gravity.TOP | Gravity.CENTER_HORIZONTAL, 0, 4, 0, 0));

        final BackupImageView avatar = new BackupImageView(getContext());
        avatar.setRoundRadius(AndroidUtilities.dp(28));
        final AvatarDrawable avatarDrawable = new AvatarDrawable();
        if (peerObject instanceof TLRPC.User) {
            avatarDrawable.setInfo(currentAccount, (TLRPC.User) peerObject);
        } else if (peerObject instanceof TLRPC.Chat) {
            avatarDrawable.setInfo(currentAccount, (TLRPC.Chat) peerObject);
        }
        avatar.getImageReceiver().setCurrentAccount(currentAccount);
        if (peerObject instanceof org.telegram.tgnet.TLObject) {
            avatar.setForUserOrChat((org.telegram.tgnet.TLObject) peerObject, avatarDrawable);
        } else {
            avatar.setImageDrawable(avatarDrawable);
        }
        ring.addView(avatar, LayoutHelper.createFrame(56, 56, Gravity.CENTER));

        final TextView title = new TextView(getContext());
        title.setTextSize(11);
        title.setSingleLine(true);
        title.setEllipsize(android.text.TextUtils.TruncateAt.END);
        title.setGravity(Gravity.CENTER_HORIZONTAL);
        title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));
        title.setText(name == null || name.length() == 0 ? "Status" : name);
        bubble.addView(title, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 20, Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL, 2, 0, 2, 4));

        bubble.setOnClickListener(v -> openStoryFor(dialogId));
        row.addView(bubble);
    }

    private void openStoryFor(long dialogId) {
        if (dialogId == 0 || getContext() == null || !getMessagesController().getStoriesController().hasStories(dialogId)) {
            return;
        }
        try {
            getOrCreateStoryViewer().open(getContext(), dialogId, StoriesListPlaceProvider.of(listView));
        } catch (Throwable ignore) {
        }
    }

    /**
     * A channel row: avatar, title and subscriber count. No options button, so the row body
     * is a plain tap target and the fragment's onClick opens the channel.
     */
    public static class ChannelRow extends UItem.UItemFactory<ManageChatUserCell> {
        static {
            setup(new ChannelRow());
        }

        @Override
        public ManageChatUserCell createView(Context context, RecyclerListView listView, int currentAccount, int classGuid, Theme.ResourcesProvider resourcesProvider) {
            return new ManageChatUserCell(context, 6, 0, false, resourcesProvider);
        }

        @Override
        public void bindView(View view, UItem item, boolean divider, UniversalAdapter adapter, UniversalRecyclerView listView) {
            final ManageChatUserCell cell = (ManageChatUserCell) view;
            final TLRPC.Chat chat = MessagesController.getInstance(adapter.currentAccount).getChat(item.dialogId);
            final CharSequence status = chat != null && chat.participants_count > 0
                    ? LocaleController.formatPluralStringComma("Subscribers", chat.participants_count)
                    : LocaleController.getString(R.string.ChannelPublic);
            cell.setData(chat, chat != null ? chat.title : "", status, divider);
        }

        public static UItem of(long chatId) {
            final UItem item = UItem.ofFactory(ChannelRow.class);
            item.dialogId = chatId;
            return item;
        }

        @Override
        public boolean isClickable() {
            return true;
        }

        @Override
        public boolean equals(UItem a, UItem b) {
            return a.dialogId == b.dialogId;
        }

        @Override
        public boolean contentsEquals(UItem a, UItem b) {
            return a.dialogId == b.dialogId;
        }
    }

    private void openChannel(long chatId) {
        if (chatId == 0) {
            return;
        }
        final android.os.Bundle args = new android.os.Bundle();
        args.putLong("chat_id", chatId);
        if (getMessagesController().checkCanOpenChat(args, this)) {
            presentFragment(new ChatActivity(args));
        }
    }
}
"""




# 13. the main tabs, in the WhatsApp order: Chats, Calls, Updates, Contacts.
#     Upstream picks the pages from the news_feed and Calls-tab config, so the
#     pages and the bar are pinned here: 0 Chats, 1 Calls, 2 Updates, 3 Contacts.
write_res(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    UPDATES_JAVA,
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("    private int positionChats() {\n        return newsTabShown ? 1 : 0;\n    }\n"
         "    private int positionNewsOrContacts() {\n        return newsTabShown ? 0 : 1;\n    }\n"
         "    /** Settings, or Calls when the user asked for that tab; with News there is no Calls tab. */\n"
         "    private static final int POSITION_CALLS_OR_SETTINGS = 2;\n"
         "    private static final int POSITION_PROFILE = 3;",
         "    private int positionChats() {\n        return 0;\n    }\n"
         "    private int positionNewsOrContacts() {\n        return 2;\n    }\n"
         "    /** NelliGram: fixed pages, Chats 0, Calls 1, Updates 2, Contacts 3. */\n"
         "    private static final int POSITION_CALLS_OR_SETTINGS = 1;\n"
         "    private static final int POSITION_PROFILE = 3;"),
        ("        tabs[INDEX_NEWS].setOnLongClickListener(this::openNewsSettings);",
         "        tabs[INDEX_NEWS].setText(\"Updates\");\n"
         "        tabs[INDEX_NEWS].setContentDescription(\"Updates\");"),
        ("    private static final int[] TABS_ORDER = {INDEX_NEWS, INDEX_CHATS, INDEX_CONTACTS, INDEX_SETTINGS, INDEX_CALLS, INDEX_PROFILE};",
         "    private static final int[] TABS_ORDER = {INDEX_CHATS, INDEX_CALLS, INDEX_NEWS, INDEX_CONTACTS};"),
        ("            case INDEX_CHATS: return positionChats();\n"
         "            case INDEX_NEWS:\n"
         "            case INDEX_CONTACTS: return positionNewsOrContacts();\n"
         "            case INDEX_SETTINGS:\n"
         "            case INDEX_CALLS: return POSITION_CALLS_OR_SETTINGS;\n"
         "            default: return POSITION_PROFILE;",
         "            case INDEX_CHATS: return 0;\n"
         "            case INDEX_CALLS: return 1;\n"
         "            case INDEX_NEWS: return 2;\n"
         "            case INDEX_CONTACTS: return 3;\n"
         "            case INDEX_SETTINGS: return 1;\n"
         "            default: return 3;"),
        ("        newsTabShown = getMessagesController().newsFeedAllowed();\n"
         "        callsTabShown = getMessagesController().callsTabShown();",
         "        newsTabShown = true;\n"
         "        callsTabShown = true;"),
        ("    private void checkOptionalTabs() {\n"
         "        final boolean news = getMessagesController().newsFeedAllowed();\n"
         "        final boolean calls = getMessagesController().callsTabShown();",
         "    private void checkOptionalTabs() {\n"
         "        final boolean news = true;\n"
         "        final boolean calls = true;"),
        ("            tabsView.setViewVisible(tabs[INDEX_NEWS], newsTabShown, animated);\n"
         "            tabsView.setViewVisible(tabs[INDEX_CONTACTS], !newsTabShown, animated);\n"
         "            tabsView.setViewVisible(tabs[INDEX_SETTINGS], !callsTabShown, animated);\n"
         "            tabsView.setViewVisible(tabs[INDEX_CALLS], callsTabShown, animated);",
         "            tabsView.setViewVisible(tabs[INDEX_CHATS], true, animated);\n"
         "            tabsView.setViewVisible(tabs[INDEX_CALLS], true, animated);\n"
         "            tabsView.setViewVisible(tabs[INDEX_CONTACTS], true, animated);"),
        ("        if (position == positionNewsOrContacts()) {\n"
         "            if (newsTabShown) {\n"
         "                return new NewsActivity();\n"
         "            }\n"
         "            Bundle args = new Bundle();\n"
         "            args.putBoolean(\"needPhonebook\", true);\n"
         "            args.putBoolean(\"needFinishFragment\", false);\n"
         "            args.putBoolean(\"hasMainTabs\", true);\n"
         "            return new ContactsActivity(args);\n"
         "        } else if (position == POSITION_CALLS_OR_SETTINGS) {",
         "        if (position == positionNewsOrContacts()) {\n"
         "            return new NelliGramUpdatesActivity();\n"
         "        } else if (position == POSITION_CALLS_OR_SETTINGS) {"),
        ("        } else if (position == POSITION_PROFILE) {\n"
         "            Bundle args = new Bundle();\n"
         "            args.putLong(\"user_id\", UserConfig.getInstance(currentAccount).getClientUserId());\n"
         "            args.putBoolean(\"my_profile\", true);\n"
         "            // args.putBoolean(\"expandPhoto\", true);\n"
         "            args.putBoolean(\"hasMainTabs\", true);\n"
         "            return new ProfileActivity(args);\n"
         "        }",
         "        } else if (position == POSITION_PROFILE) {\n"
         "            Bundle args = new Bundle();\n"
         "            args.putBoolean(\"needPhonebook\", true);\n"
         "            args.putBoolean(\"needFinishFragment\", false);\n"
         "            args.putBoolean(\"hasMainTabs\", true);\n"
         "            return new ContactsActivity(args);\n"
         "        }"),
        ("            if (currentPosition != POSITION_PROFILE) {\n"
         "                dropFragmentAtPosition(POSITION_PROFILE);\n"
         "            }",
         "            // NelliGram: Contacts keeps its page"),
    ],
)
changes.append("tabs: Chats, Calls, Updates, Contacts with a channel list on Updates")

# 13b. the Nelli AI button icon: a four point sparkle, white so it reads on the green button
write_res(
    "TMessagesProj/src/main/res/drawable/nelligram_ai.xml",
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    android:width="24dp"\n'
    '    android:height="24dp"\n'
    '    android:viewportWidth="24"\n'
    '    android:viewportHeight="24">\n'
    '    <path android:fillColor="#FFFFFFFF" android:pathData="M12,2.5 L14.3,9.7 L21.5,12 L14.3,14.3 L12,21.5 L9.7,14.3 L2.5,12 L9.7,9.7 Z"/>\n'
    '</vector>\n',
)

# 14. Settings leaves the tab bar and becomes the last item of the three-dot menu
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        if (true) {\n"
         "            io.add(R.drawable.msg_settings_old, getString(R.string.Settings), () -> {\n"
         "                presentFragment(new SettingsActivity());\n"
         "            });\n"
         "        }\n",
         ""),
        ("        io.show();\n        io.setTranslationY(-dp(64));",
         "        io.addGap();\n"
         "        io.add(R.drawable.msg_settings_old, getString(R.string.Settings), () -> {\n"
         "            presentFragment(new SettingsActivity());\n"
         "        });\n"
         "        io.show();\n        io.setTranslationY(-dp(64));"),
        ("        ActionBarMenu menu = actionBar.createMenu();\n        menu.setTranslationX(-dp(5));",
         "        ActionBarMenu menu = actionBar.createMenu();\n        menu.setTranslationX(-dp(5));\n"
         "        if (!onlySelect && folderId == 0 && communityId == 0) {\n"
         "            final ActionBarMenuItem storyCamera = menu.addItem(1002, R.drawable.outline_attach_camera_24);\n"
         "            storyCamera.setContentDescription(\"Camera\");\n"
         "            storyCamera.setOnClickListener(v -> openStoriesRecorder());\n"
         "        }"),
        ("        floatingButtonStories.setContentDescription(getString(R.string.StoryPrivacyButtonPost));\n"
         "        floatingButtonStories.setImageResource(R.drawable.outline_fab_story_24);\n"
         "        floatingButtonStories.setOnClickListener(v -> openStoriesRecorder());",
         "        // NelliGram: the bottom-right floating button opens the Nelli AI bot\n"
         "        floatingButtonStories.setContentDescription(\"Ask Nelli AI\");\n"
         "        floatingButtonStories.setImageResource(R.drawable.nelligram_ai);\n"
         "        floatingButtonStories.setOnClickListener(v -> {\n"
         "            final String nelliBot = org.telegram.messenger.BuildVars.NELLI_BOT_USERNAME;\n"
         "            if (android.text.TextUtils.isEmpty(nelliBot)) {\n"
         "                BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, \"Nelli AI is not set up yet\").show();\n"
         "            } else {\n"
         "                getMessagesController().openByUserName(nelliBot, DialogsActivity.this, 0);\n"
         "            }\n"
         "        });"),
    ],
)
changes.append("Settings: last item of the three-dot menu, bot button slot in the header")

# 15. the Nelli AI bot username: one value, empty means no button at all
patch(
    "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java",
    [
        ("    public static boolean CHECK_UPDATES = true;",
         "    public static boolean CHECK_UPDATES = true;\n"
         "    // Nelli AI: the bot the header button opens, empty means no button\n"
         "    public static String NELLI_BOT_USERNAME = \"NelliAI_bot\";"),
    ],
)


# 16. NelliGram chat list: WhatsApp-style header with a search pill and filter
#     chips, plus the dark header colour from the reference screenshot.
NELLI_FIELDS = (
    "    private FragmentSearchField fragmentSearchField;\n"
    "    private SearchTextWatcher fragmentSearchFieldWatcher;",
    "    private FragmentSearchField fragmentSearchField;\n"
    "    private SearchTextWatcher fragmentSearchFieldWatcher;\n"
    "\n"
    "    // NelliGram chat list: header, search pill and filter chips\n"
    "    private android.widget.HorizontalScrollView nelliChips;\n"
    "    private final TextView[] nelliChipButtons = new TextView[5];\n"
    "    private int nelliFilter;\n"
    "    private int nelliCustomFolder;\n"
    "    private HashSet<String> nelliFavorites = new HashSet<>();\n"
    "    private ArrayList<TLRPC.Dialog> nelliFilteredCache;\n"
    "    private static final int NELLI_CHIPS_HEIGHT = 40;",
)

NELLI_METHODS = (
    "    private void updateContextViewPosition() {",
    "    private boolean isNelliChatList() {\n"
    "        return initialDialogsType == DIALOGS_TYPE_DEFAULT && !onlySelect && folderId == 0 && communityId == 0;\n"
    "    }\n"
    "\n"
    "    private boolean nelliDark() {\n"
    "        return resourceProvider == null ? Theme.isCurrentThemeDark() : resourceProvider.isDark();\n"
    "    }\n"
    "\n"
    "    private void applyNelliHeaderColors() {\n"
    "        if (actionBar == null || !isNelliChatList()) {\n"
    "            return;\n"
    "        }\n"
    "        final boolean dark = nelliDark();\n"
    "        actionBar.setBackground(new ColorDrawable(dark ? 0xff0b1414 : 0xffffffff));\n"
    "        actionBar.setTitleColor(dark ? 0xffffffff : 0xff0b141a);\n"
    "        actionBar.setItemsColor(dark ? 0xffaebac1 : 0xff54656f, false);\n"
    "        final int headerColor = dark ? 0xff0b1414 : 0xffffffff;\n"
    "        if (fragmentSearchField != null) {\n"
    "            fragmentSearchField.setNelliPillColors(dark);\n"
    "            fragmentSearchField.setBackgroundColor(headerColor);\n"
    "        }\n"
    "        if (nelliChips != null) {\n"
    "            nelliChips.setBackgroundColor(headerColor);\n"
    "            refreshNelliChips();\n"
    "        }\n"
    "        if (floatingButtonStories != null) {\n"
    "            floatingButtonStories.setVisibility(View.GONE);\n"
    "        }\n"
    "        final org.telegram.ui.ActionBar.SimpleTextView nelliTitle = actionBar.getTitleTextView();\n"
    "        if (nelliTitle != null) {\n"
    "            nelliTitle.setTextSize(22);\n"
    "            nelliTitle.setTypeface(org.telegram.messenger.AndroidUtilities.bold());\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private android.content.SharedPreferences nelliFavoritePrefs() {\n"
    "        return ApplicationLoader.applicationContext.getSharedPreferences(\"nelligram_favorites_\" + getUserConfig().getClientUserId(), Context.MODE_PRIVATE);\n"
    "    }\n"
    "\n"
    "    private void initNelliChips(Context context) {\n"
    "        nelliFavorites = new HashSet<>(nelliFavoritePrefs().getStringSet(\"dialogs\", new HashSet<>()));\n"
    "        nelliChips = new android.widget.HorizontalScrollView(context);\n"
    "        nelliChips.setHorizontalScrollBarEnabled(false);\n"
    "        nelliChips.setOverScrollMode(View.OVER_SCROLL_NEVER);\n"
    "        final LinearLayout row = new LinearLayout(context);\n"
    "        row.setOrientation(LinearLayout.HORIZONTAL);\n"
    "        row.setGravity(Gravity.CENTER_VERTICAL);\n"
    "        row.setPadding(dp(10), 0, dp(10), 0);\n"
    "        nelliChips.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.MATCH_PARENT));\n"
    "        for (int i = 0; i < 5; i++) {\n"
    "            final int index = i;\n"
    "            final TextView chip = new TextView(context);\n"
    "            chip.setSingleLine(true);\n"
    "            chip.setGravity(Gravity.CENTER);\n"
    "            chip.setIncludeFontPadding(false);\n"
    "            chip.setTextSize(TypedValue.COMPLEX_UNIT_DIP, i == 4 ? 20 : 13);\n"
    "            chip.setPadding(dp(i == 4 ? 8 : 9), 0, dp(i == 4 ? 8 : 9), 0);\n"
    "            chip.setMinimumHeight(dp(30));\n"
    "            final LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(30));\n"
    "            lp.setMarginEnd(dp(4));\n"
    "            row.addView(chip, lp);\n"
    "            chip.setOnClickListener(v -> {\n"
    "                if (index == 4) {\n"
    "                    showNelliFolderMenu();\n"
    "                } else if (nelliFilter == index && nelliCustomFolder == 0) {\n"
    "                    if (index == 2 && nelliFavorites.isEmpty()) {\n"
    "                        showNelliFavoriteEditor();\n"
    "                    }\n"
    "                } else {\n"
    "                    nelliFilter = index;\n"
    "                    nelliCustomFolder = 0;\n"
    "                    nelliFilterChanged();\n"
    "                }\n"
    "            });\n"
    "            if (i == 2) {\n"
    "                chip.setOnLongClickListener(v -> {\n"
    "                    showNelliFavoriteEditor();\n"
    "                    return true;\n"
    "                });\n"
    "            }\n"
    "            nelliChipButtons[i] = chip;\n"
    "        }\n"
    "        refreshNelliChips();\n"
    "    }\n"
    "\n"
    "    private void refreshNelliChips() {\n"
    "        if (nelliChips == null) {\n"
    "            return;\n"
    "        }\n"
    "        int unread = 0;\n"
    "        int groups = 0;\n"
    "        final MessagesController controller = getMessagesController();\n"
    "        for (TLRPC.Dialog dialog : controller.getDialogs(0)) {\n"
    "            if (dialog == null || DialogObject.isFolderDialogId(dialog.id)) {\n"
    "                continue;\n"
    "            }\n"
    "            if (controller.isDialogUnreadForList(dialog)) {\n"
    "                unread++;\n"
    "            }\n"
    "            if (nelliIsGroup(controller, dialog)) {\n"
    "                groups++;\n"
    "            }\n"
    "        }\n"
    "        final boolean dark = nelliDark();\n"
    "        final String[] labels = {\"All\", \"Unread\" + nelliCount(unread), \"Favorites\", \"Groups\" + nelliCount(groups), \"+\"};\n"
    "        for (int i = 0; i < labels.length; i++) {\n"
    "            final TextView chip = nelliChipButtons[i];\n"
    "            if (chip == null) {\n"
    "                continue;\n"
    "            }\n"
    "            final boolean selected = i < 4 && nelliCustomFolder == 0 && i == nelliFilter;\n"
    "            chip.setText(labels[i]);\n"
    "            chip.setTextColor(selected ? (dark ? 0xffffffff : 0xff0b141a) : (dark ? 0xff929ba3 : 0xff54656f));\n"
    "            chip.setContentDescription(i == 4 ? \"Chat folders\" : labels[i]);\n"
    "            final GradientDrawable shape = new GradientDrawable();\n"
    "            shape.setCornerRadius(dp(15));\n"
    "            shape.setColor(selected ? (dark ? 0xff242625 : 0xffd9fdd3) : 0x00000000);\n"
    "            shape.setStroke(Math.max(1, dp(1)), selected ? (dark ? 0xff3a3e40 : 0xffb7dfae) : (dark ? 0xff2a3034 : 0xffdde1e3));\n"
    "            chip.setBackground(shape);\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private static boolean nelliIsGroup(MessagesController controller, TLRPC.Dialog dialog) {\n"
    "        if (dialog == null || !DialogObject.isChatDialog(dialog.id)) {\n"
    "            return false;\n"
    "        }\n"
    "        final TLRPC.Chat chat = controller.getChat(-dialog.id);\n"
    "        return chat != null && !ChatObject.isChannelAndNotMegaGroup(chat);\n"
    "    }\n"
    "\n"
    "    private static String nelliCount(int n) {\n"
    "        return n <= 0 ? \"\" : n > 99 ? \" 99+\" : \" \" + n;\n"
    "    }\n"
    "\n"
    "    private void nelliInvalidateFiltered() {\n"
    "        nelliFilteredCache = null;\n"
    "    }\n"
    "\n"
    "    private void nelliFilterChanged() {\n"
    "        nelliInvalidateFiltered();\n"
    "        refreshNelliChips();\n"
    "        if (viewPages != null && viewPages[0] != null) {\n"
    "            viewPages[0].dialogsAdapter.notifyDataSetChanged();\n"
    "        }\n"
    "        scrollToTop(false, false);\n"
    "    }\n"
    "\n"
    "    private MessagesController.DialogFilter nelliCustomFilter() {\n"
    "        if (nelliCustomFolder == 0) {\n"
    "            return null;\n"
    "        }\n"
    "        for (MessagesController.DialogFilter filter : getMessagesController().getDialogFilters()) {\n"
    "            if (filter.id == nelliCustomFolder) {\n"
    "                return filter;\n"
    "            }\n"
    "        }\n"
    "        return null;\n"
    "    }\n"
    "\n"
    "    private ArrayList<TLRPC.Dialog> nelliFilteredDialogs() {\n"
    "        if (nelliFilteredCache != null) {\n"
    "            return nelliFilteredCache;\n"
    "        }\n"
    "        final MessagesController controller = getMessagesController();\n"
    "        final MessagesController.DialogFilter custom = nelliCustomFilter();\n"
    "        final ArrayList<TLRPC.Dialog> filtered = new ArrayList<>();\n"
    "        for (TLRPC.Dialog dialog : controller.getDialogs(0)) {\n"
    "            if (dialog == null || DialogObject.isFolderDialogId(dialog.id)) {\n"
    "                continue;\n"
    "            }\n"
    "            if (nelliFilter == 1 && !controller.isDialogUnreadForList(dialog)) {\n"
    "                continue;\n"
    "            }\n"
    "            if (nelliFilter == 2 && !nelliFavorites.contains(String.valueOf(dialog.id))) {\n"
    "                continue;\n"
    "            }\n"
    "            if (nelliFilter == 3 && !nelliIsGroup(controller, dialog)) {\n"
    "                continue;\n"
    "            }\n"
    "            if (nelliFilter == 4 && (custom == null || !custom.includesDialog(getAccountInstance(), dialog.id, dialog))) {\n"
    "                continue;\n"
    "            }\n"
    "            filtered.add(dialog);\n"
    "        }\n"
    "        nelliFilteredCache = filtered;\n"
    "        return filtered;\n"
    "    }\n"
    "\n"
    "    private void showNelliFolderMenu() {\n"
    "        final ArrayList<MessagesController.DialogFilter> custom = new ArrayList<>();\n"
    "        for (MessagesController.DialogFilter filter : getMessagesController().getDialogFilters()) {\n"
    "            if (!filter.isDefault() && !filter.locked) {\n"
    "                custom.add(filter);\n"
    "            }\n"
    "        }\n"
    "        final ArrayList<CharSequence> labels = new ArrayList<>();\n"
    "        labels.add(\"Create chat folder\");\n"
    "        labels.add(\"Edit Favorites\");\n"
    "        labels.add(\"Manage chat folders\");\n"
    "        for (MessagesController.DialogFilter filter : custom) {\n"
    "            labels.add(filter.name);\n"
    "        }\n"
    "        if (getParentActivity() == null) {\n"
    "            return;\n"
    "        }\n"
    "        showDialog(new AlertDialog.Builder(getParentActivity()).setTitle(\"Chat filters\")\n"
    "                .setItems(labels.toArray(new CharSequence[0]), (dialog, index) -> {\n"
    "                    if (index == 0) {\n"
    "                        presentFragment(new FilterCreateActivity());\n"
    "                    } else if (index == 1) {\n"
    "                        showNelliFavoriteEditor();\n"
    "                    } else if (index == 2) {\n"
    "                        presentFragment(new FiltersSetupActivity());\n"
    "                    } else {\n"
    "                        nelliFilter = 4;\n"
    "                        nelliCustomFolder = custom.get(index - 3).id;\n"
    "                        nelliFilterChanged();\n"
    "                    }\n"
    "                }).create());\n"
    "    }\n"
    "\n"
    "    private void showNelliFavoriteEditor() {\n"
    "        final ArrayList<Long> ids = new ArrayList<>();\n"
    "        final ArrayList<CharSequence> labels = new ArrayList<>();\n"
    "        for (TLRPC.Dialog dialog : getMessagesController().getDialogs(0)) {\n"
    "            if (dialog == null || DialogObject.isFolderDialogId(dialog.id)) {\n"
    "                continue;\n"
    "            }\n"
    "            final String title = DialogObject.getName(currentAccount, dialog.id);\n"
    "            if (TextUtils.isEmpty(title)) {\n"
    "                continue;\n"
    "            }\n"
    "            ids.add(dialog.id);\n"
    "            labels.add((nelliFavorites.contains(String.valueOf(dialog.id)) ? \"\\u2713 \" : \"\") + title);\n"
    "        }\n"
    "        if (ids.isEmpty() || getParentActivity() == null) {\n"
    "            return;\n"
    "        }\n"
    "        showDialog(new AlertDialog.Builder(getParentActivity()).setTitle(\"Favorites\")\n"
    "                .setItems(labels.toArray(new CharSequence[0]), (dialog, index) -> {\n"
    "                    final String key = String.valueOf(ids.get(index));\n"
    "                    if (!nelliFavorites.remove(key)) {\n"
    "                        nelliFavorites.add(key);\n"
    "                    }\n"
    "                    nelliFavoritePrefs().edit().putStringSet(\"dialogs\", new HashSet<>(nelliFavorites)).apply();\n"
    "                    nelliFilterChanged();\n"
    "                    showNelliFavoriteEditor();\n"
    "                })\n"
    "                .setNegativeButton(getString(R.string.Close), null).create());\n"
    "    }\n"
    "\n"
    "    private void updateContextViewPosition() {",
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        NELLI_FIELDS,
        NELLI_METHODS,
        ("                } else if (child == topPanelLayout || child == topBubblesFadeView || child == filterTabsView) {",
         "                } else if (child == nelliChips) {\n"
         "                    childTop = actionBar.getMeasuredHeight() + dp(SEARCH_FIELD_HEIGHT);\n"
         "                    if (hasStories) {\n"
         "                        childTop += dp(DialogStoriesCell.HEIGHT_IN_DP);\n"
         "                    }\n"
         "                    if (filterTabsView != null && filterTabsView.getVisibility() == View.VISIBLE) {\n"
         "                        childTop += filterTabsView.getMeasuredHeight();\n"
         "                    }\n"
         "                } else if (child == topPanelLayout || child == topBubblesFadeView || child == filterTabsView) {"),
        ("        if (filterTabsView != null) {\n"
         "            filterTabsView.setTranslationY(totalOffset - searchOffset);\n"
         "            filtersTabVisibility = filterTabsView.getAlpha();\n"
         "            filtersTabHeight = (dp(36 + 7) + filterTabsView.getUnreadOnlyBannerHeight()) * filtersTabVisibility;\n"
         "            totalOffset += filtersTabHeight;\n"
         "        }",
         "        if (filterTabsView != null) {\n"
         "            filterTabsView.setTranslationY(totalOffset - searchOffset);\n"
         "            filtersTabVisibility = filterTabsView.getAlpha();\n"
         "            filtersTabHeight = (dp(36 + 7) + filterTabsView.getUnreadOnlyBannerHeight()) * filtersTabVisibility;\n"
         "            totalOffset += filtersTabHeight;\n"
         "        }\n"
         "        if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "            nelliChips.setTranslationY(totalOffset - searchOffset);\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "        }"),
        ("            final float filterTabsHeight = dp(36 + 14) + (filterTabsView != null ? filterTabsView.getUnreadOnlyBannerHeight() : 0);\n"
         "            t += (int) (filterTabsHeight * filterTabsVisibility);\n"
         "            additionalPadding += (int) (filterTabsHeight * filterTabsVisibility);",
         "            final float filterTabsHeight = dp(36 + 14) + (filterTabsView != null ? filterTabsView.getUnreadOnlyBannerHeight() : 0);\n"
         "            t += (int) (filterTabsHeight * filterTabsVisibility);\n"
         "            additionalPadding += (int) (filterTabsHeight * filterTabsVisibility);\n"
         "            if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "                t += (int) (dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha());\n"
         "                additionalPadding += (int) (dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha());\n"
         "            }"),
        ("        if (dialogsType == DIALOGS_TYPE_DEFAULT) {\n"
         "            if (folderId == 0 && isAllChatsUnreadOnlyList()) {",
         "        if (dialogsType == DIALOGS_TYPE_DEFAULT) {\n"
         "            if (folderId == 0 && nelliChips != null && (nelliFilter != 0 || nelliCustomFolder != 0)) {\n"
         "                return nelliFilteredDialogs();\n"
         "            }\n"
         "            if (folderId == 0 && isAllChatsUnreadOnlyList()) {"),
        ("            if (folderId == 0 && isAllChatsUnreadOnlyList()) {\n"
         "                return messagesController.dialogsUnreadOnly;",
         "            // NelliGram: the main chat list always shows every chat. Stock's\n"
         "            // show-unread-only mode (or a frozen snapshot) leaves this list\n"
         "            // holding just the service bots, and this UI has no toggle for it.\n"
         "            if (folderId == 0 && !isNelliChatList() && isAllChatsUnreadOnlyList()) {\n"
         "                return messagesController.dialogsUnreadOnly;"),
        ("    private void checkUi_filterTabsVisible() {\n"
         "        final float factor = getFilterTabsVisibilityFactor(true);",
         "    private void checkUi_filterTabsVisible() {\n"
         "        final float factor = getFilterTabsVisibilityFactor(true);\n"
         "        if (nelliChips != null) {\n"
         "            final float chipsFactor = (searchIsShowed || actionBar != null && actionBar.isActionModeShowed()) ? 0f : 1f - getRightSlidingProgress();\n"
         "            nelliChips.setAlpha(chipsFactor);\n"
         "            nelliChips.setVisibility(chipsFactor > 0 ? View.VISIBLE : View.GONE);\n"
         "        }"),
        ("            for (int a = 0; a < viewPages.length; a++) {\n"
         "                final ViewPage viewPage = viewPages[a];\n"
         "                final boolean isUnread = pageHidesRead(viewPage);",
         "            if (nelliChips != null) {\n"
         "                nelliInvalidateFiltered();\n"
         "                refreshNelliChips();\n"
         "            }\n"
         "            for (int a = 0; a < viewPages.length; a++) {\n"
         "                final ViewPage viewPage = viewPages[a];\n"
         "                final boolean isUnread = pageHidesRead(viewPage);"),
        ("        } else if (id == NotificationCenter.updateInterfaces) {\n"
         "            Integer mask = (Integer) args[0];\n"
         "            updateVisibleRows(mask);",
         "        } else if (id == NotificationCenter.updateInterfaces) {\n"
         "            Integer mask = (Integer) args[0];\n"
         "            updateVisibleRows(mask);"),
        ("        } else if (id == NotificationCenter.dialogFiltersUpdated) {\n"
         "            updateFilterTabs(true, true);",
         "        } else if (id == NotificationCenter.dialogFiltersUpdated) {\n"
         "            if (nelliChips != null) {\n"
         "                nelliInvalidateFiltered();\n"
         "                refreshNelliChips();\n"
         "            }\n"
         "            updateFilterTabs(true, true);"),
        ("            contentView.addView(filterTabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP, 4, 0, 4, 0));",
         "            contentView.addView(filterTabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP, 4, 0, 4, 0));\n"
         "            initNelliChips(context);\n"
         "            contentView.addView(nelliChips, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, NELLI_CHIPS_HEIGHT, Gravity.TOP));"),
        ("        if (hasMainTabs) {\n"
         "            actionBar.getTitlesContainer().setTranslationX(dp(4));\n"
         "            ThemeBind.actionBarTitleColor(actionBar, Theme.key_telegram_color_dialogsLogo, getResourceProvider());\n"
         "        }",
         "        if (hasMainTabs) {\n"
         "            actionBar.getTitlesContainer().setTranslationX(dp(4));\n"
         "            ThemeBind.actionBarTitleColor(actionBar, Theme.key_telegram_color_dialogsLogo, getResourceProvider());\n"
         "        }\n"
         "        applyNelliHeaderColors();"),
        ("            actionBarDefaultPaint.setColor(getThemedColor(Theme.key_windowBackgroundWhite));\n"
         "            cellDelegateThemeColors();",
         "            actionBarDefaultPaint.setColor(getThemedColor(Theme.key_windowBackgroundWhite));\n"
         "            cellDelegateThemeColors();\n"
         "            applyNelliHeaderColors();"),
    ],
)
changes.append("DialogsActivity: NelliGram header, search pill, filter chips with real unread/favorites/groups data")

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/FragmentSearchField.java",
    [
        ("    private Drawable bg;",
         "    private Drawable bg;\n"
         "    private boolean nelliPill;\n"
         "    private boolean nelliPillDark;"),
        ("    @Override\n    public void updateColors() {",
         "    public void setNelliPillColors(boolean dark) {\n"
         "        nelliPill = true;\n"
         "        nelliPillDark = dark;\n"
         "        updateColors();\n"
         "        editText.setHintTextColor(dark ? 0xff9ba0a4 : 0xff667781);\n"
         "        editText.setTextColor(dark ? 0xffe9edef : 0xff111b21);\n"
         "        searchIcon.setColorFilter(dark ? 0xff9ba0a4 : 0xff54656f, PorterDuff.Mode.MULTIPLY);\n"
         "    }\n"
         "\n"
         "    @Override\n"
         "    public void updateColors() {"),
        ("        bg = isSectionBackground ?\n"
         "            Theme.createRoundRectDrawableShadowed(dp(20), getThemedColor(Theme.key_windowBackgroundWhite)) :\n"
         "            Theme.createRoundRectDrawable(dp(20), isWhiteBackground ? getThemedColor(Theme.key_windowBackgroundWhite) : getThemedColor(Theme.key_windowBackgroundWhiteBlackText, isDark ? 0.07f : 0.05f));",
         "        if (nelliPill) {\n"
         "            bg = Theme.createRoundRectDrawable(dp(24), nelliPillDark ? 0xff23282c : 0xfff0f2f5);\n"
         "        } else {\n"
         "        bg = isSectionBackground ?\n"
         "            Theme.createRoundRectDrawableShadowed(dp(20), getThemedColor(Theme.key_windowBackgroundWhite)) :\n"
         "            Theme.createRoundRectDrawable(dp(20), isWhiteBackground ? getThemedColor(Theme.key_windowBackgroundWhite) : getThemedColor(Theme.key_windowBackgroundWhiteBlackText, isDark ? 0.07f : 0.05f));\n"
         "        }"),
    ],
)
changes.append("FragmentSearchField: flat rounded search pill in the header")


print("nelligram brand patch applied:")
for c in changes:
    print("  " + c)

# 14. build 31: one flat header, no second tab row, pager owns horizontal drags
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        contentView.addView(fragmentSearchField, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 48, Gravity.TOP, 7, -2, 7, 0));",
         "        contentView.addView(fragmentSearchField, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 48, Gravity.TOP, 12, -2, 12, 0));"),
        ("        contentView.addView(floatingButtonStories, FragmentFloatingButton.createSubButtonLayoutParams());",
         "        // NelliGram: the stock story button is never added to the chat list"),
        ("        floatingButton3 = new FragmentFloatingButton(context, resourceProvider);\n        contentView.addView(floatingButton3, FragmentFloatingButton.createDefaultLayoutParams());",
         "        final FrameLayout nelliFab = new FrameLayout(context);\n"
         "        final GradientDrawable nelliFabBg = new GradientDrawable();\n"
         "        nelliFabBg.setShape(GradientDrawable.RECTANGLE);\n"
         "        nelliFabBg.setCornerRadius(dp(18));\n"
         "        nelliFabBg.setColor(0xffffffff);\n"
         "        nelliFab.setBackground(nelliFabBg);\n"
         "        nelliFab.setElevation(dp(4));\n"
         "        final ImageView nelliFabIcon = new ImageView(context);\n"
         "        nelliFabIcon.setImageResource(R.drawable.nelligram_chat_fab);\n"
         "        nelliFab.addView(nelliFabIcon, LayoutHelper.createFrame(26, 26, Gravity.CENTER));\n"
         "        nelliFab.setContentDescription(\"New message\");\n"
         "        nelliFab.setOnClickListener(v -> {\n"
         "            if (initialDialogsType == DIALOGS_TYPE_WIDGET) {\n"
         "                return;\n"
         "            }\n"
         "            if (MessagesController.getInstance(currentAccount).isFrozen()) {\n"
         "                AccountFrozenAlert.show(currentAccount);\n"
         "                return;\n"
         "            }\n"
         "            openWriteContacts();\n"
         "        });\n"
         "        nelliFab.setOnLongClickListener(v -> {\n"
         "            final String nelliBot = org.telegram.messenger.BuildVars.NELLI_BOT_USERNAME;\n"
         "            if (android.text.TextUtils.isEmpty(nelliBot)) {\n"
         "                BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, \"Nelli AI is not set up yet\").show();\n"
         "            } else {\n"
         "                getMessagesController().openByUserName(nelliBot, DialogsActivity.this, 0);\n"
         "            }\n"
         "            return true;\n"
         "        });\n"
         "        contentView.addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, 16));\n"),
        ("        contentView.addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, 16));\n"
         "\n"
         "        floatingButton3.setOnClickListener(v -> {",
         "        contentView.addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, 16));\n"
         "\n"
         "        // NelliGram: the stock compose button is still built because the\n"
         "        // listeners below reference it, but it is never added to contentView,\n"
         "        // so it cannot appear; the white square button above is the visible one.\n"
         "        floatingButton3 = new FragmentFloatingButton(context, resourceProvider);\n"
         "        floatingButton3.setOnClickListener(v -> {"),
        ("    public boolean canParentTabsSlide(MotionEvent ev, boolean forward) {\n        if (searchIsShowed",
         "    public boolean canParentTabsSlide(MotionEvent ev, boolean forward) {\n"
         "        if (isNelliChatList()) {\n"
         "            return !searchIsShowed && (actionBar == null || !actionBar.isActionModeShowed());\n"
         "        }\n"
         "        if (searchIsShowed"),
        ("    private float getFilterTabsVisibilityFactor(boolean includeSearch) {\n        final float factor1",
         "    private float getFilterTabsVisibilityFactor(boolean includeSearch) {\n"
         "        if (isNelliChatList()) {\n"
         "            return 0f;\n"
         "        }\n"
         "        final float factor1"),
    ],
)
changes.append("build 31: flat header, no folder tab row, main pager takes horizontal drags")

# 16. build 35: load the archived folder so its dialogs arrive and the Archived
# row is drawn above the chat rows with its unread count. Upstream only ever
# asks for folder 0, so folder 1 stayed empty, checkArchiveFolder() saw no
# archived chats, no row was created and the archived chats were unreachable.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("            messagesController.loadDialogs(0, 0, 100, true);\n"
         "            messagesController.loadHintDialogs();",
         "            messagesController.loadDialogs(0, 0, 100, true);\n"
         "            messagesController.loadDialogs(1, 0, 100, true);\n"
         "            messagesController.loadHintDialogs();"),
    ],
)
changes.append("DialogsActivity: archived folder 1 loaded, so the Archived row exists")

# 17. build 38: the chat-list chips were cosmetic. The filter only applied when
# the page reported folder 0 and no community, so a chosen chip could highlight
# while the list kept showing every dialog; and the chip was never reset, so a
# filter picked once could stick. Apply the filter whenever the chips exist, and
# always open on All. The active-tab pill is also narrowed to sit behind the icon.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("            if (folderId == 0 && nelliChips != null && (nelliFilter != 0 || nelliCustomFolder != 0)) {",
         "            if (nelliChips != null && (nelliFilter != 0 || nelliCustomFolder != 0)) {"),
        ("            contentView.addView(filterTabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP, 4, 0, 4, 0));\n"
         "            initNelliChips(context);",
         "            contentView.addView(filterTabsView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP, 4, 0, 4, 0));\n"
         "            // NelliGram: the list always opens on All, never on a remembered chip\n"
         "            nelliFilter = 0;\n"
         "            nelliCustomFolder = 0;\n"
         "            nelliInvalidateFiltered();\n"
         "            initNelliChips(context);"),
    ],
)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/glass/GlassTabView.java",
    [
        ("            final float nelliPillW = Math.min(viewWidth, dpf2(56));\n"
         "            final float nelliPillH = dpf2(30);",
         "            final float nelliPillW = Math.min(viewWidth, dpf2(44));\n"
         "            final float nelliPillH = dpf2(28);"),
    ],
)
changes.append("chat list: chip filter always applied, list opens on All, active pill narrowed to 44x28dp")

# 18. build 38: returning to the Chats tab rebuilt the page without reloading the
# folders, so the list came back holding only the first cached rows (the service
# bots). Reload both folders whenever the page is built, not only on first run.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("            dialogsLoaded[currentAccount] = true;\n"
         "        }\n"
         "    }",
         "            dialogsLoaded[currentAccount] = true;\n"
         "        } else {\n"
         "            // NelliGram: a tab round trip rebuilt this page without reloading\n"
         "            // the folders, and the list came back holding only the first\n"
         "            // cached rows. Reload both folders on every build of the page.\n"
         "            accountInstance.getMessagesController().loadDialogs(0, 0, 100, true);\n"
         "            accountInstance.getMessagesController().loadDialogs(1, 0, 100, true);\n"
         "        }\n"
         "    }"),
    ],
)
changes.append("DialogsActivity: folders reloaded on every page build, not only the first")

# 19. build 39: the compose button was added to contentView, whose width runs past
# the screen, so it sat half off the right edge and over the tab bar; attach it to
# the fragment root and lift it clear of the footer. The active-tab pill is smaller
# still so it hugs the icon instead of covering the label.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        contentView.addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, 16));",
         "        ((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 16));"),
    ],
)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/glass/GlassTabView.java",
    [
        ("            final float nelliPillW = Math.min(viewWidth, dpf2(44));\n"
         "            final float nelliPillH = dpf2(28);",
         "            final float nelliPillW = Math.min(viewWidth, dpf2(36));\n"
         "            final float nelliPillH = dpf2(22);"),
    ],
)
changes.append("compose button on the fragment root above the footer, active pill 36x22dp")

# 20. build 40: the footer background is the blurred capsule drawable, which insets
# itself and leaves rounded ends, so the bar never reaches the screen edges and the
# chat rows stay visible through it. Paint the bar flat and opaque instead.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("        tabsView.setBackground(tabsViewBackground);",
         "        tabsView.setBackground(tabsViewBackground);\n"
         "        // NelliGram: flat, opaque, full-width footer. The blurred capsule\n"
         "        // drawable insets itself, so the bar stopped short of both edges and\n"
         "        // the chat rows showed through it.\n"
         "        ThemeBind.backgroundColor(tabsView, org.telegram.ui.ActionBar.Theme.key_windowBackgroundWhite, resourceProvider);"),
    ],
)
changes.append("footer: flat opaque full-width bar instead of the inset blurred capsule")

# 21. build 42: swiping a chat row archived it, which is Telegram's default swipe
# action and not what this app should do. Default the swipe to mark-as-read instead.
patch(
    "TMessagesProj/src/main/java/org/telegram/messenger/SharedConfig.java",
    [
        ("        } else if (!MessagesController.getInstance(currentAccount).dialogFilters.isEmpty()) {\n"
         "            return SwipeGestureSettingsView.SWIPE_GESTURE_FOLDERS;\n"
         "\n"
         "        }\n"
         "        return SwipeGestureSettingsView.SWIPE_GESTURE_ARCHIVE;",
         "        } else if (!MessagesController.getInstance(currentAccount).dialogFilters.isEmpty()) {\n"
         "            return SwipeGestureSettingsView.SWIPE_GESTURE_FOLDERS;\n"
         "\n"
         "        }\n"
         "        // NelliGram: a swipe marks the chat read; it never archives it\n"
         "        return SwipeGestureSettingsView.SWIPE_GESTURE_READ;"),
    ],
)
changes.append("chat rows: swipe marks as read instead of archiving")

# 22. build 43: the footer bar was painted flat, but the wrapper around it still
# carried the blurred drawable, so the bar stayed translucent and rows showed
# through it at the edges. Paint the wrapper flat too.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("        tabsViewWrapper.setClipToPadding(false);",
         "        tabsViewWrapper.setClipToPadding(false);\n"
         "        // NelliGram: the wrapper behind the tab bar must be opaque too, or\n"
         "        // the chat rows show through the bar at its edges.\n"
         "        ThemeBind.backgroundColor(tabsViewWrapper, org.telegram.ui.ActionBar.Theme.key_windowBackgroundWhite, resourceProvider);"),
    ],
)
changes.append("footer wrapper painted opaque as well")

# 23. build 44: WhatsApp has no green circular action button on Calls or Contacts.
# Keep the button objects (their listeners and setButtonVisible calls still run)
# but never add them to the view, so neither screen draws one.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/CallLogActivity.java",
    [
        ("\t\tcontentView.addView(floatingButton, FragmentFloatingButton.createDefaultLayoutParams());",
         "\t\t// NelliGram: no green circular call button on this screen"),
    ],
)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ContactsActivity.java",
    [
        ("            contentView.addView(floatingButton, FragmentFloatingButton.createDefaultLayoutParams());",
         "            // NelliGram: no green circular add-contact button on this screen"),
    ],
)
changes.append("Calls and Contacts: stock green circular buttons no longer added")

# 24. build 45: the active-tab pill was centred on the cell, not on the icon, so it
# drifted off the icon while the tabs animated. Centre it on the icon's own bounds.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Components/glass/GlassTabView.java",
    [
        ("            final float nelliPillW = Math.min(viewWidth, dpf2(36));\n"
         "            final float nelliPillH = dpf2(22);\n"
         "            tmpRectF.set((viewWidth - nelliPillW) / 2f, dpf2(1), (viewWidth + nelliPillW) / 2f, dpf2(1) + nelliPillH);",
         "            final float nelliPillW = Math.min(viewWidth, dpf2(36));\n"
         "            final float nelliPillH = dpf2(22);\n"
         "            final float nelliCx = imageView.getX() + imageView.getWidth() / 2f;\n"
         "            final float nelliCy = imageView.getY() + imageView.getHeight() / 2f;\n"
         "            tmpRectF.set(nelliCx - nelliPillW / 2f, nelliCy - nelliPillH / 2f, nelliCx + nelliPillW / 2f, nelliCy + nelliPillH / 2f);"),
    ],
)
changes.append("active-tab pill centred on the icon so it tracks the tab animation")

# 25. build 46: on scroll the search bar, the chips and the Archived row slide away
# and a search icon appears in the action bar (stock searchItem, which the big
# search field normally hides). Scrolling back up restores them.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private boolean isNelliChatList() {",
         "    private float nelliHeaderHide;\n"
         "    private int nelliBaseTopPadding = -1;\n"
         "    private android.animation.ValueAnimator nelliHeaderAnimator;\n"
         "\n"
         "    private void nelliSetHeaderHide(float h) {\n"
         "        if (h < 0f) h = 0f;\n"
         "        if (h > 1f) h = 1f;\n"
         "        if (Math.abs(h - nelliHeaderHide) < 0.005f) return;\n"
         "        nelliHeaderHide = h;\n"
         "        if (fragmentSearchField != null) {\n"
         "            fragmentSearchField.setTranslationY(-h * dp(48));\n"
         "            fragmentSearchField.setAlpha(1f - h);\n"
         "        }\n"
         "        if (nelliChips != null) {\n"
         "            nelliChips.setTranslationY(-h * dp(NELLI_CHIPS_HEIGHT));\n"
         "            nelliChips.setAlpha(1f - h);\n"
         "        }\n"
         "        if (searchItem != null && isNelliChatList()) {\n"
         "            searchItem.setVisibility(h > 0.5f && !searchIsShowed ? View.VISIBLE : View.GONE);\n"
         "        }\n"
         "        if (viewPages != null) {\n"
         "            for (int a = 0; a < viewPages.length; a++) {\n"
         "                final DialogsRecyclerView lv = viewPages[a].listView;\n"
         "                if (lv == null) continue;\n"
         "                if (nelliBaseTopPadding <= 0) nelliBaseTopPadding = lv.topPadding;\n"
         "                lv.topPadding = Math.max(0, (int) (nelliBaseTopPadding - h * dp(48 + NELLI_CHIPS_HEIGHT)));\n"
         "                lv.setPadding(lv.getPaddingLeft(), lv.topPadding, lv.getPaddingRight(), lv.getPaddingBottom());\n"
         "            }\n"
         "        }\n"
         "    }\n"
         "\n"
         "    private boolean isNelliChatList() {"),
        ("                    checkListLoad(viewPage);\n"
         "                    invalidateScrollY = true;",
         "                    checkListLoad(viewPage);\n"
         "                    invalidateScrollY = true;\n"
         "                    if (isNelliChatList() && !searchIsShowed && dy != 0) {\n"
         "                        final float nelliTarget = dy > 0 ? 1f : 0f;\n"
         "                        if (Math.abs(nelliTarget - nelliHeaderHide) > 0.01f) {\n"
         "                            if (nelliHeaderAnimator != null) nelliHeaderAnimator.cancel();\n"
         "                            nelliHeaderAnimator = android.animation.ValueAnimator.ofFloat(nelliHeaderHide, nelliTarget);\n"
         "                            nelliHeaderAnimator.setDuration(180);\n"
         "                            nelliHeaderAnimator.addUpdateListener(animation -> nelliSetHeaderHide(((Float) animation.getAnimatedValue())));\n"
         "                            nelliHeaderAnimator.start();\n"
         "                        }\n"
         "                    }"),
    ],
)
changes.append("chat list: search bar, chips and header slide away on scroll, search icon returns them")

# 26. build 47: light mode was fake - isCurrentThemeDark() was forced true, so the
# day theme still rendered dark. With the override gone the theme decides again, so
# the compose button follows it: white square on dark, WhatsApp green on light.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        nelliFabBg.setColor(0xffffffff);",
         "        nelliFabBg.setColor(nelliDark() ? 0xffffffff : 0xff25d366);"),
        ("        nelliFabIcon.setImageResource(R.drawable.nelligram_chat_fab);",
         "        nelliFabIcon.setImageResource(R.drawable.nelligram_chat_fab);\n"
         "        nelliFabIcon.setColorFilter(nelliDark() ? 0xff111b21 : 0xffffffff);"),
    ],
)
changes.append("light mode restored: theme decides dark/light, compose button follows it")

# 27. build 48: light mode was still dark because the branding pass copied the whole
# night palette into ThemeColors.defaultColors and into day/arctic/bluebubbles, so the
# day theme rendered night colours everywhere the day file did not override. The copy
# is gone: day.attheme keeps the WhatsApp light palette, night.attheme keeps the dark
# one, and defaultColors stays the stock light table.
changes.append("light mode: night palette no longer forced into the day theme or default colours")

# 28. build 49: profiles show the numeric ID next to the username - the user id on a
# user profile, the chat id on a group or channel.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java",
    [
        ("    private int usernameRow;",
         "    private int usernameRow;\n"
         "    private int nelliIdRow;"),
        ("        usernameRow = -1;",
         "        usernameRow = -1;\n"
         "        nelliIdRow = -1;"),
        ("                if (user != null && username != null) {\n"
         "                    usernameRow = rowCount++;\n"
         "                }",
         "                if (user != null && username != null) {\n"
         "                    usernameRow = rowCount++;\n"
         "                }\n"
         "                if (user != null) {\n"
         "                    nelliIdRow = rowCount++;\n"
         "                }"),
        ("            usernameRow = rowCount++;\n"
         "            if (actionsView == null) {",
         "            usernameRow = rowCount++;\n"
         "            nelliIdRow = rowCount++;\n"
         "            if (actionsView == null) {"),
        ("            } else if (position == usernameRow || position == setUsernameRow) {",
         "            } else if (position == usernameRow || position == setUsernameRow || position == nelliIdRow) {"),
        ("                    } else if (position == usernameRow) {\n"
         "                        String username = null;",
         "                    } else if (position == nelliIdRow) {\n"
         "                        detailCell.setTextAndValue(\"ID\", String.valueOf(Math.abs(userId != 0 ? userId : chatId)), false);\n"
         "                    } else if (position == usernameRow) {\n"
         "                        String username = null;"),
    ],
)
changes.append("profiles: numeric user or chat ID row next to the username")

# 29. build 50: hidden chats. Hide selected chats from the selection menu, keep them
# in a per-account set, drop them from the list, and reveal them again by long-pressing
# the NelliGram title.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private int nelliFilter;",
         "    private static final int nelliHide = 1100;\n"
         "    private HashSet<String> nelliHidden = new HashSet<>();\n"
         "    private boolean nelliShowHidden;\n"
         "    private int nelliFilter;"),
        ("        nelliFavorites = new HashSet<>(nelliFavoritePrefs().getStringSet(\"dialogs\", new HashSet<>()));",
         "        nelliFavorites = new HashSet<>(nelliFavoritePrefs().getStringSet(\"dialogs\", new HashSet<>()));\n"
         "        nelliHidden = new HashSet<>(nelliFavoritePrefs().getStringSet(\"hidden\", new HashSet<>()));"),
        ("            return nelliFilteredDialogs();",
         "            return nelliApplyHidden(nelliFilteredDialogs());"),
        ("            return messagesController.getDialogs(folderId);",
         "            return nelliApplyHidden(messagesController.getDialogs(folderId));"),
        ("    private boolean isNelliChatList() {",
         "    private ArrayList<TLRPC.Dialog> nelliApplyHidden(ArrayList<TLRPC.Dialog> list) {\n"
         "        if (nelliShowHidden || nelliHidden.isEmpty() || list == null || list.isEmpty()) {\n"
         "            return list;\n"
         "        }\n"
         "        final ArrayList<TLRPC.Dialog> out = new ArrayList<>(list.size());\n"
         "        for (int a = 0; a < list.size(); a++) {\n"
         "            final TLRPC.Dialog d = list.get(a);\n"
         "            if (d != null && nelliHidden.contains(String.valueOf(d.id))) continue;\n"
         "            out.add(d);\n"
         "        }\n"
         "        return out;\n"
         "    }\n"
         "\n"
         "    private void nelliHideSelected() {\n"
         "        if (selectedDialogs == null || selectedDialogs.isEmpty()) return;\n"
         "        final HashSet<String> hidden = new HashSet<>(nelliFavoritePrefs().getStringSet(\"hidden\", new HashSet<>()));\n"
         "        for (int a = 0; a < selectedDialogs.size(); a++) {\n"
         "            hidden.add(String.valueOf(selectedDialogs.get(a)));\n"
         "        }\n"
         "        nelliFavoritePrefs().edit().putStringSet(\"hidden\", hidden).apply();\n"
         "        nelliHidden = hidden;\n"
         "        nelliShowHidden = false;\n"
         "        selectedDialogs.clear();\n"
         "        hideActionMode(true);\n"
         "        nelliInvalidateFiltered();\n"
         "        if (viewPages != null) {\n"
         "            for (int a = 0; a < viewPages.length; a++) {\n"
         "                if (viewPages[a] != null && viewPages[a].dialogsAdapter != null) viewPages[a].dialogsAdapter.notifyDataSetChanged();\n"
         "            }\n"
         "        }\n"
         "        updateVisibleRows(0);\n"
         "        BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, \"Chat hidden. Long-press the title to show hidden chats.\").show();\n"
         "    }\n"
         "\n"
         "    private boolean isNelliChatList() {"),
        ("        blockItem = otherItem.addSubItem(block, R.drawable.msg_block, LocaleController.getString(R.string.BlockUser));",
         "        blockItem = otherItem.addSubItem(block, R.drawable.msg_block, LocaleController.getString(R.string.BlockUser));\n"
         "        otherItem.addSubItem(nelliHide, R.drawable.msg_archive, \"Hide chat\");"),
        ("                } else if (id == pin || id == read || id == delete || id == clear || id == mute || id == archive || id == block || id == archive2 || id == pin2) {",
         "                } else if (id == nelliHide) {\n"
         "                    nelliHideSelected();\n"
         "                } else if (id == pin || id == read || id == delete || id == clear || id == mute || id == archive || id == block || id == archive2 || id == pin2) {"),
        ("        nelliTitle.setTypeface(org.telegram.messenger.AndroidUtilities.bold());",
         "        nelliTitle.setTypeface(org.telegram.messenger.AndroidUtilities.bold());\n"
         "        nelliTitle.setOnLongClickListener(v -> {\n"
         "            nelliShowHidden = !nelliShowHidden;\n"
         "            nelliInvalidateFiltered();\n"
         "            if (viewPages != null) {\n"
         "                for (int a = 0; a < viewPages.length; a++) {\n"
         "                    if (viewPages[a] != null && viewPages[a].dialogsAdapter != null) viewPages[a].dialogsAdapter.notifyDataSetChanged();\n"
         "                }\n"
         "            }\n"
         "            updateVisibleRows(0);\n"
         "            BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, nelliShowHidden ? \"Hidden chats shown\" : \"Hidden chats hidden\").show();\n"
         "            return true;\n"
         "        });"),
    ],
)
changes.append("hidden chats: hide from the selection menu, reveal by long-pressing the title")

# 51. new chats join the selected hand-picked folder
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private int nelliFilter;",
         "    public static int nelliActiveFolder;\n"
         "    private int nelliFilter;"),
        ("    private void nelliFilterChanged() {\n        nelliInvalidateFiltered();",
         "    private void nelliFilterChanged() {\n"
         "        nelliActiveFolder = nelliFilter == 4 ? nelliCustomFolder : 0;\n"
         "        nelliInvalidateFiltered();"),
        ("    private boolean isNelliChatList() {",
         "    public static void nelliAddChatToFolder(BaseFragment fragment, int account, long dialogId, int folderId) {\n"
         "        if (fragment == null || folderId == 0) return;\n"
         "        final MessagesController controller = MessagesController.getInstance(account);\n"
         "        MessagesController.DialogFilter target = null;\n"
         "        for (int a = 0; a < controller.getDialogFilters().size(); a++) {\n"
         "            MessagesController.DialogFilter filter = controller.getDialogFilters().get(a);\n"
         "            if (filter.id == folderId) { target = filter; break; }\n"
         "        }\n"
         "        if (target == null || target.locked) return;\n"
         "        if (target.includesDialog(AccountInstance.getInstance(account), dialogId)) return;\n"
         "        target.neverShow.remove(Long.valueOf(dialogId));\n"
         "        if (!target.alwaysShow.contains(dialogId)) target.alwaysShow.add(dialogId);\n"
         "        FilterCreateActivity.saveFilterToServer(target, target.flags, target.name, target.entities, target.title_noanimate, target.color, target.alwaysShow, target.neverShow, target.pinnedDialogs, false, false, true, true, false, fragment, null);\n"
         "    }\n"
         "\n"
         "    private boolean isNelliChatList() {"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
    [
        ("    @Override\n    public void onResume() {\n        super.onResume();\n        checkShowBlur(false);",
         "    @Override\n    public void onResume() {\n        super.onResume();\n"
         "        // NelliGram: a chat started while a hand-picked folder chip is selected joins that folder\n"
         "        if (dialog_id != 0 && DialogsActivity.nelliActiveFolder != 0 && getMessagesController().getDialog(dialog_id) == null) {\n"
         "            DialogsActivity.nelliAddChatToFolder(this, currentAccount, dialog_id, DialogsActivity.nelliActiveFolder);\n"
         "        }\n"
         "        checkShowBlur(false);"),
    ],
)
changes.append("new chats join the selected hand-picked folder")

# 52. Nelli AI button opens a sheet of preset prompts and sends the chosen one
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        ((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 16));",
         "        ((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 16));\n"
         "\n"
         "        final FrameLayout nelliAiFab = new FrameLayout(context);\n"
         "        final GradientDrawable nelliAiFabBg = new GradientDrawable();\n"
         "        nelliAiFabBg.setShape(GradientDrawable.OVAL);\n"
         "        nelliAiFabBg.setColor(nelliDark() ? 0xff2a3942 : 0xff25d366);\n"
         "        nelliAiFab.setBackground(nelliAiFabBg);\n"
         "        nelliAiFab.setElevation(dp(4));\n"
         "        final ImageView nelliAiFabIcon = new ImageView(context);\n"
         "        nelliAiFabIcon.setImageResource(R.drawable.nelligram_ai);\n"
         "        nelliAiFabIcon.setColorFilter(0xffffffff);\n"
         "        nelliAiFab.addView(nelliAiFabIcon, LayoutHelper.createFrame(24, 24, Gravity.CENTER));\n"
         "        nelliAiFab.setContentDescription(\"Nelli AI\");\n"
         "        nelliAiFab.setOnClickListener(v -> showNelliAiSheet());\n"
         "        ((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(48, 48, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 20, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 84));"),
        ("    private boolean isNelliChatList() {",
         "    private void showNelliAiSheet() {\n"
         "        if (getParentActivity() == null) {\n"
         "            return;\n"
         "        }\n"
         "        final String bot = org.telegram.messenger.BuildVars.NELLI_BOT_USERNAME;\n"
         "        if (android.text.TextUtils.isEmpty(bot)) {\n"
         "            BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, \"Nelli AI is not set up yet\").show();\n"
         "            return;\n"
         "        }\n"
         "        final String[] prompts = new String[]{\n"
         "                \"Summarise my unread chats\",\n"
         "                \"What did I miss today?\",\n"
         "                \"Draft a reply to my last message\",\n"
         "                \"Translate this message into English\",\n"
         "                \"Explain this photo\",\n"
         "                \"Write a WhatsApp status for me\"\n"
         "        };\n"
         "        final BottomSheet[] holder = new BottomSheet[1];\n"
         "        final LinearLayout layout = new LinearLayout(getContext());\n"
         "        layout.setOrientation(LinearLayout.VERTICAL);\n"
         "        layout.setPadding(dp(8), dp(8), dp(8), dp(8));\n"
         "        final TextView header = new TextView(getContext());\n"
         "        header.setText(\"Ask Nelli AI\");\n"
         "        header.setTextSize(17);\n"
         "        header.setTypeface(AndroidUtilities.bold());\n"
         "        header.setTextColor(getThemedColor(Theme.key_dialogTextBlack));\n"
         "        header.setPadding(dp(16), dp(14), dp(16), dp(10));\n"
         "        layout.addView(header);\n"
         "        for (int a = 0; a < prompts.length; a++) {\n"
         "            final String prompt = prompts[a];\n"
         "            final TextView row = new TextView(getContext());\n"
         "            row.setText(prompt);\n"
         "            row.setTextSize(15);\n"
         "            row.setTextColor(getThemedColor(Theme.key_dialogTextBlack));\n"
         "            row.setPadding(dp(16), dp(14), dp(16), dp(14));\n"
         "            row.setBackground(Theme.createSelectorDrawable(getThemedColor(Theme.key_listSelector), 1));\n"
         "            row.setOnClickListener(v -> {\n"
         "                if (holder[0] != null) {\n"
         "                    holder[0].dismiss();\n"
         "                }\n"
         "                sendNelliAiPrompt(prompt);\n"
         "            });\n"
         "            layout.addView(row, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));\n"
         "        }\n"
         "        final BottomSheet.Builder builder = new BottomSheet.Builder(getParentActivity(), false, getResourceProvider());\n"
         "        builder.setCustomView(layout);\n"
         "        holder[0] = builder.create();\n"
         "        showDialog(holder[0]);\n"
         "    }\n"
         "\n"
         "    private void sendNelliAiPrompt(String prompt) {\n"
         "        final String bot = org.telegram.messenger.BuildVars.NELLI_BOT_USERNAME;\n"
         "        if (android.text.TextUtils.isEmpty(bot)) {\n"
         "            return;\n"
         "        }\n"
         "        final TLRPC.User user = getMessagesController().getUser(bot);\n"
         "        if (user == null) {\n"
         "            getMessagesController().openByUserName(bot, DialogsActivity.this, 0);\n"
         "            return;\n"
         "        }\n"
         "        final org.telegram.messenger.SendMessagesHelper.SendMessageParams params = new org.telegram.messenger.SendMessagesHelper.SendMessageParams();\n"
         "        params.message = prompt;\n"
         "        params.peer = user.id;\n"
         "        org.telegram.messenger.SendMessagesHelper.getInstance(currentAccount).sendMessage(params);\n"
         "        presentFragment(ChatActivity.of(user.id));\n"
         "    }\n"
         "\n"
         "    private boolean isNelliChatList() {"),
    ],
)
changes.append("Nelli AI button opens a sheet of preset prompts")

# 54. custom folders appear as chips in the row, and the row refreshes when a folder is created
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private final TextView[] nelliChipButtons = new TextView[5];",
         "    private final TextView[] nelliChipButtons = new TextView[5];\n"
         "    private final ArrayList<TextView> nelliCustomChips = new ArrayList<>();\n"
         "    private LinearLayout nelliChipRow;"),
        ("        nelliChips.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.MATCH_PARENT));",
         "        nelliChips.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.MATCH_PARENT));\n"
         "        nelliChipRow = row;"),
        ("            shape.setStroke(Math.max(1, dp(1)), selected ? (dark ? 0xff3a3e40 : 0xffb7dfae) : (dark ? 0xff2a3034 : 0xffdde1e3));\n"
         "            chip.setBackground(shape);\n"
         "        }\n"
         "    }",
         "            shape.setStroke(Math.max(1, dp(1)), selected ? (dark ? 0xff3a3e40 : 0xffb7dfae) : (dark ? 0xff2a3034 : 0xffdde1e3));\n"
         "            chip.setBackground(shape);\n"
         "        }\n"
         "        nelliRefreshCustomChips();\n"
         "    }\n"
         "\n"
         "    private void nelliRefreshCustomChips() {\n"
         "        if (nelliChipRow == null || nelliChipButtons[4] == null) {\n"
         "            return;\n"
         "        }\n"
         "        for (int a = 0; a < nelliCustomChips.size(); a++) {\n"
         "            nelliChipRow.removeView(nelliCustomChips.get(a));\n"
         "        }\n"
         "        nelliCustomChips.clear();\n"
         "        final Context chipContext = nelliChipRow.getContext();\n"
         "        final boolean dark = nelliDark();\n"
         "        int insertAt = nelliChipRow.indexOfChild(nelliChipButtons[4]);\n"
         "        if (insertAt < 0) {\n"
         "            insertAt = nelliChipRow.getChildCount();\n"
         "        }\n"
         "        for (MessagesController.DialogFilter filter : getMessagesController().getDialogFilters()) {\n"
         "            if (filter.isDefault() || filter.locked) {\n"
         "                continue;\n"
         "            }\n"
         "            final MessagesController.DialogFilter folder = filter;\n"
         "            final boolean selected = nelliCustomFolder == folder.id;\n"
         "            final TextView chip = new TextView(chipContext);\n"
         "            chip.setSingleLine(true);\n"
         "            chip.setGravity(Gravity.CENTER);\n"
         "            chip.setIncludeFontPadding(false);\n"
         "            chip.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);\n"
         "            chip.setPadding(dp(9), 0, dp(9), 0);\n"
         "            chip.setMinimumHeight(dp(30));\n"
         "            chip.setText(folder.name);\n"
         "            chip.setContentDescription(folder.name);\n"
         "            chip.setTextColor(selected ? (dark ? 0xffffffff : 0xff0b141a) : (dark ? 0xff929ba3 : 0xff54656f));\n"
         "            final GradientDrawable shape = new GradientDrawable();\n"
         "            shape.setCornerRadius(dp(15));\n"
         "            shape.setColor(selected ? (dark ? 0xff242625 : 0xffd9fdd3) : 0x00000000);\n"
         "            shape.setStroke(Math.max(1, dp(1)), selected ? (dark ? 0xff3a3e40 : 0xffb7dfae) : (dark ? 0xff2a3034 : 0xffdde1e3));\n"
         "            chip.setBackground(shape);\n"
         "            chip.setOnClickListener(v -> {\n"
         "                nelliFilter = 4;\n"
         "                nelliCustomFolder = folder.id;\n"
         "                nelliFilterChanged();\n"
         "            });\n"
         "            final LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(30));\n"
         "            lp.setMarginEnd(dp(4));\n"
         "            nelliChipRow.addView(chip, insertAt++, lp);\n"
         "            nelliCustomChips.add(chip);\n"
         "        }\n"
         "    }"),
        ("    public void onResume() {\n        super.onResume();\n        listViewTick();",
         "    public void onResume() {\n"
         "        super.onResume();\n"
         "        refreshNelliChips();\n"
         "        listViewTick();"),
    ],
)
changes.append("custom folders as chips; chip row refreshes on resume")

# 55. the hidden-chat reveal lives on the NelliGram header title (long-press), not on a tab label
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        nelliTitle.setOnLongClickListener(v -> {\n"
         "            nelliShowHidden = !nelliShowHidden;\n"
         "            nelliInvalidateFiltered();\n"
         "            if (viewPages != null) {\n"
         "                for (int a = 0; a < viewPages.length; a++) {\n"
         "                    if (viewPages[a] != null && viewPages[a].dialogsAdapter != null) viewPages[a].dialogsAdapter.notifyDataSetChanged();\n"
         "                }\n"
         "            }\n"
         "            updateVisibleRows(0);\n"
         "            BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, nelliShowHidden ? \"Hidden chats shown\" : \"Hidden chats hidden\").show();\n"
         "            return true;\n"
         "        });\n"
         "        }\n"
         "    }",
         "        }\n"
         "        nelliAttachHiddenToggle();\n"
         "    }\n"
         "\n"
         "    private void nelliToggleHidden() {\n"
         "        nelliShowHidden = !nelliShowHidden;\n"
         "        nelliInvalidateFiltered();\n"
         "        if (viewPages != null) {\n"
         "            for (int a = 0; a < viewPages.length; a++) {\n"
         "                if (viewPages[a] != null && viewPages[a].dialogsAdapter != null) {\n"
         "                    viewPages[a].dialogsAdapter.notifyDataSetChanged();\n"
         "                }\n"
         "            }\n"
         "        }\n"
         "        updateVisibleRows(0);\n"
         "        BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, nelliShowHidden ? \"Hidden chats shown\" : \"Hidden chats hidden\").show();\n"
         "    }\n"
         "\n"
         "    private void nelliAttachHiddenToggle() {\n"
         "        if (actionBar == null) {\n"
         "            return;\n"
         "        }\n"
         "        final View.OnLongClickListener toggle = v -> {\n"
         "            nelliToggleHidden();\n"
         "            return true;\n"
         "        };\n"
         "        actionBar.setOnLongClickListener(toggle);\n"
         "        actionBar.setLongClickable(true);\n"
         "        final SimpleTextView titleOne = actionBar.getTitleTextView();\n"
         "        if (titleOne != null) {\n"
         "            titleOne.setOnLongClickListener(toggle);\n"
         "            titleOne.setLongClickable(true);\n"
         "        }\n"
         "        final SimpleTextView titleTwo = actionBar.getTitleTextView2();\n"
         "        if (titleTwo != null) {\n"
         "            titleTwo.setOnLongClickListener(toggle);\n"
         "            titleTwo.setLongClickable(true);\n"
         "        }\n"
         "        final FrameLayout titles = actionBar.getTitlesContainer();\n"
         "        if (titles != null) {\n"
         "            titles.setOnLongClickListener(toggle);\n"
         "            titles.setLongClickable(true);\n"
         "        }\n"
         "    }"),
    ],
)
changes.append("hidden chats: long-press the NelliGram header title to reveal")

# 56. solid Nelli AI sheet, header stays above the list, FABs clear of the footer
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        final BottomSheet.Builder builder = new BottomSheet.Builder(getParentActivity(), false, getResourceProvider());\n"
         "        builder.setCustomView(layout);\n"
         "        holder[0] = builder.create();\n"
         "        showDialog(holder[0]);",
         "        layout.setBackgroundColor(getThemedColor(Theme.key_dialogBackground));\n"
         "        final android.widget.ScrollView nelliAiScroller = new android.widget.ScrollView(getContext());\n"
         "        nelliAiScroller.setFillViewport(true);\n"
         "        nelliAiScroller.addView(layout, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));\n"
         "        final BottomSheet.Builder builder = new BottomSheet.Builder(getParentActivity(), false, getResourceProvider());\n"
         "        builder.setCustomView(nelliAiScroller);\n"
         "        builder.setApplyBottomPadding(true);\n"
         "        holder[0] = builder.create();\n"
         "        holder[0].setBackgroundColorKey(Theme.key_dialogBackground);\n"
         "        showDialog(holder[0]);"),
        ("    private float nelliHeaderHide;",
         "    private float nelliHeaderHide;\n"
         "    private float nelliChipsBaseY;"),
        ("        if (nelliChips != null) {\n"
         "            nelliChips.setTranslationY(-h * dp(NELLI_CHIPS_HEIGHT));\n"
         "            nelliChips.setAlpha(1f - h);\n"
         "        }",
         "        if (nelliChips != null) {\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY - h * dp(NELLI_CHIPS_HEIGHT));\n"
         "            nelliChips.setAlpha(1f - h);\n"
         "        }"),
        ("        if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "            nelliChips.setTranslationY(totalOffset - searchOffset);\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "        }",
         "        if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "            nelliChipsBaseY = totalOffset - searchOffset;\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY - nelliHeaderHide * dp(NELLI_CHIPS_HEIGHT));\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "        }"),
        ("        if (nelliChips != null) {\n"
         "            nelliChips.setBackgroundColor(headerColor);\n"
         "            refreshNelliChips();\n"
         "        }",
         "        if (nelliChips != null) {\n"
         "            nelliChips.setBackgroundColor(headerColor);\n"
         "            refreshNelliChips();\n"
         "            nelliChips.bringToFront();\n"
         "        }\n"
         "        if (fragmentSearchField != null) {\n"
         "            fragmentSearchField.bringToFront();\n"
         "        }"),
        ("        ((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 16));",
         "        ((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 36));"),
        ("        ((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(48, 48, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 20, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 84));",
         "        ((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(48, 48, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 20, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 104));"),
    ],
)
changes.append("solid AI sheet, header above list, FAB margins")

# 58. Maven Central rate-limits the runner (HTTP 429 on kotlin-gradle-plugins-bom); use
# Google's Maven Central mirror ahead of it, in both the buildscript and the project repositories.
patch(
    "build.gradle",
    [
        ("    repositories {\n        mavenCentral()\n        google()",
         "    repositories {\n"
         "        maven { url 'https://maven-central.storage-download.googleapis.com/maven2/' }\n"
         "        mavenCentral()\n"
         "        google()"),
    ],
)

patch(
    "settings.gradle",
    [
        ("dependencyResolutionManagement {\n    repositories {\n        google()\n        mavenCentral()\n    }\n}",
         "dependencyResolutionManagement {\n"
         "    repositories {\n"
         "        google()\n"
         "        maven { url 'https://maven-central.storage-download.googleapis.com/maven2/' }\n"
         "        mavenCentral()\n"
         "    }\n"
         "}"),
    ],
)
changes.append("gradle: maven central mirror ahead of mavenCentral")

# 57. Updates: a Status section above the channels feed
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NewsActivity.java",
    [
        ("    @Override\n    public View createView(Context context) {",
         "    private LinearLayout nelliStatusBlock;\n"
         "\n"
         "    private void nelliBuildStatusBlock(Context context) {\n"
         "        nelliStatusBlock = new LinearLayout(context);\n"
         "        nelliStatusBlock.setOrientation(LinearLayout.VERTICAL);\n"
         "        nelliStatusBlock.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));\n"
         "        final TextView statusLabel = new TextView(context);\n"
         "        statusLabel.setText(\"Status\");\n"
         "        statusLabel.setTextSize(13);\n"
         "        statusLabel.setTypeface(org.telegram.messenger.AndroidUtilities.bold());\n"
         "        statusLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));\n"
         "        statusLabel.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(6), AndroidUtilities.dp(16), AndroidUtilities.dp(2));\n"
         "        nelliStatusBlock.addView(statusLabel, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));\n"
         "\n"
         "        final LinearLayout statusRow = new LinearLayout(context);\n"
         "        statusRow.setOrientation(LinearLayout.HORIZONTAL);\n"
         "        statusRow.setGravity(Gravity.CENTER_VERTICAL);\n"
         "        statusRow.setPadding(AndroidUtilities.dp(16), 0, AndroidUtilities.dp(16), 0);\n"
         "        final FrameLayout badge = new FrameLayout(context);\n"
         "        final android.graphics.drawable.GradientDrawable ring = new android.graphics.drawable.GradientDrawable();\n"
         "        ring.setShape(android.graphics.drawable.GradientDrawable.OVAL);\n"
         "        ring.setColor(0xff25d366);\n"
         "        badge.setBackground(ring);\n"
         "        final ImageView plus = new ImageView(context);\n"
         "        plus.setImageResource(R.drawable.msg_add);\n"
         "        plus.setColorFilter(0xffffffff);\n"
         "        badge.addView(plus, LayoutHelper.createFrame(18, 18, Gravity.CENTER));\n"
         "        statusRow.addView(badge, LayoutHelper.createFrame(40, 40, Gravity.CENTER_VERTICAL));\n"
         "        final LinearLayout texts = new LinearLayout(context);\n"
         "        texts.setOrientation(LinearLayout.VERTICAL);\n"
         "        final TextView title = new TextView(context);\n"
         "        title.setText(\"My status\");\n"
         "        title.setTextSize(16);\n"
         "        title.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteBlackText));\n"
         "        final TextView sub = new TextView(context);\n"
         "        sub.setText(\"Tap to add status update\");\n"
         "        sub.setTextSize(13);\n"
         "        sub.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));\n"
         "        texts.addView(title, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT));\n"
         "        texts.addView(sub, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT));\n"
         "        statusRow.addView(texts, LayoutHelper.createLinear(LayoutHelper.WRAP_CONTENT, LayoutHelper.WRAP_CONTENT, 16, 0, 0, 0));\n"
         "        statusRow.setContentDescription(\"My status\");\n"
         "        statusRow.setOnClickListener(v -> nelliOpenStatus());\n"
         "        nelliStatusBlock.addView(statusRow, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, 56));\n"
         "\n"
         "        final TextView channelsLabel = new TextView(context);\n"
         "        channelsLabel.setText(\"Channels\");\n"
         "        channelsLabel.setTextSize(13);\n"
         "        channelsLabel.setTypeface(org.telegram.messenger.AndroidUtilities.bold());\n"
         "        channelsLabel.setTextColor(Theme.getColor(Theme.key_windowBackgroundWhiteGrayText));\n"
         "        channelsLabel.setPadding(AndroidUtilities.dp(16), AndroidUtilities.dp(4), AndroidUtilities.dp(16), AndroidUtilities.dp(6));\n"
         "        nelliStatusBlock.addView(channelsLabel, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT));\n"
         "    }\n"
         "\n"
         "    private void nelliOpenStatus() {\n"
         "        if (getParentActivity() == null) {\n"
         "            return;\n"
         "        }\n"
         "        try {\n"
         "            org.telegram.ui.Stories.recorder.StoryRecorder.getInstance(getParentActivity(), currentAccount).open(null);\n"
         "        } catch (Exception e) {\n"
         "            org.telegram.messenger.FileLog.e(e);\n"
         "        }\n"
         "    }\n"
         "\n"
         "    @Override\n    public View createView(Context context) {"),
        ("        root.addView(pager, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT, Gravity.FILL));",
         "        root.addView(pager, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT, Gravity.FILL));\n"
         "        nelliBuildStatusBlock(context);\n"
         "        root.addView(nelliStatusBlock, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 104, Gravity.TOP));"),
        ("    private void updateListPaddings() {\n        int top = getHeaderHeight();",
         "    private void updateListPaddings() {\n"
         "        if (nelliStatusBlock != null) {\n"
         "            nelliStatusBlock.setTranslationY(getSearchFieldTop() + dp(DialogsActivity.SEARCH_FIELD_HEIGHT));\n"
         "            final int wanted = !searching && !searchResultsVisible ? View.VISIBLE : View.GONE;\n"
         "            if (nelliStatusBlock.getVisibility() != wanted) {\n"
         "                nelliStatusBlock.setVisibility(wanted);\n"
         "            }\n"
         "        }\n"
         "        int top = getHeaderHeight();"),
        ("            int listTop = (i == SEARCH ? getSearchFieldOpenTop() : getSearchFieldTop()) + dp(DialogsActivity.SEARCH_FIELD_HEIGHT);",
         "            int listTop = (i == SEARCH ? getSearchFieldOpenTop() : getSearchFieldTop()) + dp(DialogsActivity.SEARCH_FIELD_HEIGHT);\n"
         "            if (i != SEARCH && nelliStatusBlock != null && nelliStatusBlock.getVisibility() == View.VISIBLE) {\n"
         "                listTop += dp(104);\n"
         "            }"),
    ],
)
changes.append("updates tab: Status section above the channels feed")

# 59. stop rebuilding the chip row from the theme pass (it re-entered layout and froze
# the list), and keep the hidden-chat long press on the title text only
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        if (nelliChips != null) {\n"
         "            nelliChips.setBackgroundColor(headerColor);\n"
         "            refreshNelliChips();\n"
         "            nelliChips.bringToFront();\n"
         "        }\n"
         "        if (fragmentSearchField != null) {\n"
         "            fragmentSearchField.bringToFront();\n"
         "        }",
         "        if (nelliChips != null) {\n"
         "            nelliChips.setBackgroundColor(headerColor);\n"
         "        }"),
        ("            contentView.addView(nelliChips, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, NELLI_CHIPS_HEIGHT, Gravity.TOP));",
         "            contentView.addView(nelliChips, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, NELLI_CHIPS_HEIGHT, Gravity.TOP));\n"
         "            if (fragmentSearchField != null) {\n"
         "                fragmentSearchField.bringToFront();\n"
         "            }\n"
         "            nelliChips.bringToFront();"),
        ("        actionBar.setOnLongClickListener(toggle);\n"
         "        actionBar.setLongClickable(true);\n"
         "        final SimpleTextView titleOne = actionBar.getTitleTextView();",
         "        final SimpleTextView titleOne = actionBar.getTitleTextView();"),
        ("        final FrameLayout titles = actionBar.getTitlesContainer();\n"
         "        if (titles != null) {\n"
         "            titles.setOnLongClickListener(toggle);\n"
         "            titles.setLongClickable(true);\n"
         "        }\n"
         "    }",
         "    }"),
    ],
)
changes.append("chips no longer rebuilt from the theme pass; long press only on the title text")

# 60. search filter tabs: smaller labels and tighter gaps so the whole row fits instead
# of the last tab hanging off the right edge
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Adapters/FiltersView.java",
    [
        ("            titleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);",
         "            titleView.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12.5f);"),
        ("                outRect.left = AndroidUtilities.dp(8);",
         "                outRect.left = AndroidUtilities.dp(6);"),
        ("                    outRect.right = AndroidUtilities.dp(10);",
         "                    outRect.right = AndroidUtilities.dp(8);"),
        ("                    outRect.left = AndroidUtilities.dp(10);",
         "                    outRect.left = AndroidUtilities.dp(8);"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        filtersView.setPadding(0, dp(3), 0, dp(3));",
         "        filtersView.setPadding(dp(6), dp(3), dp(6), dp(3));"),
    ],
)
changes.append("search filter tabs sized to fit the row")

# 61. the Kotlin plugin BOM is resolved through the Gradle Plugin Portal, which also
# rate-limits the runner; give plugin resolution the same mirror, portal last.
patch(
    "settings.gradle",
    [
        ("pluginManagement {\n"
         "    // media3 (TMessagesProj_Modules/media, Telegram's fork) is an included build since 1.11.\n"
         "    includeBuild('TMessagesProj_Modules/media/build-logic-settings')\n"
         "}",
         "pluginManagement {\n"
         "    repositories {\n"
         "        maven { url 'https://maven-central.storage-download.googleapis.com/maven2/' }\n"
         "        mavenCentral()\n"
         "        google()\n"
         "        gradlePluginPortal()\n"
         "    }\n"
         "    // media3 (TMessagesProj_Modules/media, Telegram's fork) is an included build since 1.11.\n"
         "    includeBuild('TMessagesProj_Modules/media/build-logic-settings')\n"
         "}"),
    ],
)
changes.append("gradle: plugin resolution uses the maven central mirror first")

# 62. chips pinned under the search bar; stories leave the chat list
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "            nelliChipsBaseY = totalOffset - searchOffset;\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY - nelliHeaderHide * dp(NELLI_CHIPS_HEIGHT));\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "        }",
         "        if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "            nelliChipsBaseY = (fragmentSearchField != null ? fragmentSearchField.getTranslationY() : 0f) + dp(SEARCH_FIELD_HEIGHT);\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY);\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "        }"),
        ("        if (nelliChips != null) {\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY - h * dp(NELLI_CHIPS_HEIGHT));\n"
         "            nelliChips.setAlpha(1f - h);\n"
         "        }",
         "        if (nelliChips != null) {\n"
         "            nelliChips.setAlpha(1f - h);\n"
         "            if (viewPages != null) {\n"
         "                for (int a = 0; a < viewPages.length; a++) {\n"
         "                    if (viewPages[a] != null && viewPages[a].listView != null) {\n"
         "                        viewPages[a].listView.requestLayout();\n"
         "                    }\n"
         "                }\n"
         "            }\n"
         "        }"),
        ("        dialogStoriesCellVisible = onlySelfStories || newVisibility;",
         "        // NelliGram: stories belong to the Updates tab, not above the chat list\n"
         "        if (isNelliChatList()) {\n"
         "            newVisibility = false;\n"
         "            onlySelfStories = false;\n"
         "        }\n"
         "        dialogStoriesCellVisible = onlySelfStories || newVisibility;"),
    ],
)

patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NewsActivity.java",
    [
        ("            final int wanted = !searching && !searchResultsVisible ? View.VISIBLE : View.GONE;",
         "            final int wanted = !searching ? View.VISIBLE : View.GONE;"),
    ],
)
changes.append("chips pinned under the search bar; stories moved out of the chat list")

# 63. Updates: real story circles (Telegram's own stories cell, so the story viewer,
# seen state and the add-story flow all behave as they do everywhere else)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NewsActivity.java",
    [
        ("    private LinearLayout nelliStatusBlock;",
         "    private LinearLayout nelliStatusBlock;\n"
         "    private org.telegram.ui.Stories.DialogStoriesCell nelliStoriesCell;"),
        ("        nelliStatusBlock.addView(statusRow, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, 56));",
         "        nelliStoriesCell = new org.telegram.ui.Stories.DialogStoriesCell(context, this, currentAccount, org.telegram.ui.Stories.DialogStoriesCell.TYPE_DIALOGS);\n"
         "        nelliStatusBlock.addView(nelliStoriesCell, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, org.telegram.ui.Stories.DialogStoriesCell.HEIGHT_IN_DP));"),
        ("        root.addView(nelliStatusBlock, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 104, Gravity.TOP));",
         "        root.addView(nelliStatusBlock, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 128, Gravity.TOP));"),
        ("                listTop += dp(104);",
         "                listTop += dp(128);"),
    ],
)
changes.append("updates tab: story circles row above the channels")

# 64. keep the chat list's stories cell hidden without touching the effectively-final
# locals the animator captures
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        // NelliGram: stories belong to the Updates tab, not above the chat list\n"
         "        if (isNelliChatList()) {\n"
         "            newVisibility = false;\n"
         "            onlySelfStories = false;\n"
         "        }\n"
         "        dialogStoriesCellVisible = onlySelfStories || newVisibility;",
         "        dialogStoriesCellVisible = onlySelfStories || newVisibility;"),
        ("    public void updateStoriesVisibility(boolean animated) {\n"
         "        if (dialogStoriesCell == null",
         "    public void updateStoriesVisibility(boolean animated) {\n"
         "        // NelliGram: stories belong to the Updates tab, not above the chat list\n"
         "        if (isNelliChatList()) {\n"
         "            dialogStoriesCellVisible = false;\n"
         "            hasStories = false;\n"
         "            if (dialogStoriesCell != null) {\n"
         "                dialogStoriesCell.setVisibility(View.GONE);\n"
         "            }\n"
         "            return;\n"
         "        }\n"
         "        if (dialogStoriesCell == null"),
    ],
)
changes.append("chat list stories cell hidden without breaking the animator captures")

# 66. the Updates tab's Status block never reached the screen: it was pinned to a
#     fixed 128dp frame that is shorter than its own children, sat under the
#     pager in z-order, and its stories cell was never given a collapse progress
#     or an update pass, so it measured and drew nothing.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NewsActivity.java",
    [
        # the block is as tall as its contents, not a fixed 128dp that clips them
        ('        nelliBuildStatusBlock(context);\n'
         '        root.addView(nelliStatusBlock, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 128, Gravity.TOP));',
         '        nelliBuildStatusBlock(context);\n'
         '        root.addView(nelliStatusBlock, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.WRAP_CONTENT, Gravity.TOP));\n'
         '        // NelliGram: keep the status block above the feed pager and the header glass\n'
         '        nelliStatusBlock.setElevation(AndroidUtilities.dp(6));\n'
         '        nelliStatusBlock.bringToFront();'),
        # the feeds start below the block's real height
        ('            if (i != SEARCH && nelliStatusBlock != null && nelliStatusBlock.getVisibility() == View.VISIBLE) {\n'
         '                listTop += dp(128);\n'
         '            }',
         '            if (i != SEARCH && nelliStatusBlock != null && nelliStatusBlock.getVisibility() == View.VISIBLE) {\n'
         '                listTop += Math.max(dp(128), nelliStatusBlock.getMeasuredHeight());\n'
         '            }'),
        # give the stories cell a laid-out state and one update pass
        ('        nelliStoriesCell = new org.telegram.ui.Stories.DialogStoriesCell(context, this, currentAccount, org.telegram.ui.Stories.DialogStoriesCell.TYPE_DIALOGS);\n'
         '        nelliStatusBlock.addView(nelliStoriesCell, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, org.telegram.ui.Stories.DialogStoriesCell.HEIGHT_IN_DP));',
         '        nelliStoriesCell = new org.telegram.ui.Stories.DialogStoriesCell(context, this, currentAccount, org.telegram.ui.Stories.DialogStoriesCell.TYPE_DIALOGS);\n'
         '        nelliStatusBlock.addView(nelliStoriesCell, LayoutHelper.createLinear(LayoutHelper.MATCH_PARENT, org.telegram.ui.Stories.DialogStoriesCell.HEIGHT_IN_DP));\n'
         '        nelliStoriesCell.setProgressToCollapse(0f, false);'),
    ],
)
changes.append("Updates tab: status block sized to its contents, raised above the pager, stories cell given progress and an update pass")

# 67. the Updates tab is NelliGramUpdatesActivity, not NewsActivity, and its own
#     stories strip never drew: fillStories swallowed every failure behind one
#     catch, so a throw before the first bubble left the row empty and the item
#     collapsed to nothing, and bindView gave up on any recycled view whose child
#     was not a LinearLayout. Build the My status bubble outside the risky part,
#     rebuild the row when needed, and give the strip a floor height.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    [
        # 1. a floor height so an empty row can never collapse the item
        ('            scroll.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, AndroidUtilities.dp(96)));\n'
         '            return scroll;',
         '            scroll.addView(row, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, AndroidUtilities.dp(96)));\n'
         '            scroll.setMinimumHeight(AndroidUtilities.dp(96));\n'
         '            return scroll;'),
        # 2. never give up on a recycled view: rebuild the row instead of returning
        ('            if (scroll.getChildCount() == 0 || !(scroll.getChildAt(0) instanceof LinearLayout)) {\n'
         '                return;\n'
         '            }',
         '            if (scroll.getChildCount() == 0 || !(scroll.getChildAt(0) instanceof LinearLayout)) {\n'
         '                scroll.removeAllViews();\n'
         '                final LinearLayout freshRow = new LinearLayout(scroll.getContext());\n'
         '                freshRow.setOrientation(LinearLayout.HORIZONTAL);\n'
         '                scroll.addView(freshRow, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, AndroidUtilities.dp(96)));\n'
         '            }'),
        # 3. My status is always built, and only the peer loop can be swallowed
        ('    private void fillStories(LinearLayout row) {\n'
         '        try {\n'
         '            final StoriesController stories = getMessagesController().getStoriesController();\n'
         '            final TLRPC.User self = UserConfig.getInstance(currentAccount).getCurrentUser();\n'
         '            addBubble(row, self != null ? self.id : 0, self, "My status", self != null && stories.hasSelfStories());\n'
         '            final ArrayList<TL_stories.PeerStories> peers = stories.getDialogListStories();',
         '    private void fillStories(LinearLayout row) {\n'
         '        final TLRPC.User self = UserConfig.getInstance(currentAccount).getCurrentUser();\n'
         '        StoriesController stories = null;\n'
         '        try {\n'
         '            stories = getMessagesController().getStoriesController();\n'
         '        } catch (Throwable ignore) {\n'
         '        }\n'
         '        // NelliGram: the self bubble is built first and cannot be lost to a failure below\n'
         '        addBubble(row, self != null ? self.id : 0, self, "My status", self != null && stories != null && stories.hasSelfStories());\n'
         '        if (stories == null) {\n'
         '            return;\n'
         '        }\n'
         '        try {\n'
         '            final ArrayList<TL_stories.PeerStories> peers = stories.getDialogListStories();'),
        # 4. tapping My status with no story opens the recorder, as WhatsApp does
        ('    private void openStoryFor(long dialogId) {\n'
         '        if (dialogId == 0 || getContext() == null || !getMessagesController().getStoriesController().hasStories(dialogId)) {\n'
         '            return;\n'
         '        }',
         '    private void openStoryFor(long dialogId) {\n'
         '        if (dialogId == 0 || getContext() == null) {\n'
         '            return;\n'
         '        }\n'
         '        final TLRPC.User self = UserConfig.getInstance(currentAccount).getCurrentUser();\n'
         '        if (self != null && dialogId == self.id && !getMessagesController().getStoriesController().hasStories(dialogId)) {\n'
         '            try {\n'
         '                org.telegram.ui.Stories.recorder.StoryRecorder.getInstance(getParentActivity(), currentAccount).open(null);\n'
         '            } catch (Throwable ignore) {\n'
         '            }\n'
         '            return;\n'
         '        }\n'
         '        if (!getMessagesController().getStoriesController().hasStories(dialogId)) {\n'
         '            return;\n'
         '        }'),
    ],
)
changes.append("Updates tab: stories strip always builds My status, rebuilds its row, and opens the recorder from an empty My status")


# 69. the chip row is pinned over the list, and the list scrolls under it: the top row of the
#     list showed through the band between the action bar and the chips. Put an opaque band
#     behind the chips, from the top of the page down to the chips' own top, so list content
#     clips below the chip row instead of bleeding above it.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private android.widget.HorizontalScrollView nelliChips;\n",
         "    private android.widget.HorizontalScrollView nelliChips;\n"
         "    private android.view.View nelliHeaderBand;\n"),
        ("            initNelliChips(context);\n"
         "            contentView.addView(nelliChips, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, NELLI_CHIPS_HEIGHT, Gravity.TOP));\n",
         "            initNelliChips(context);\n"
         "            nelliHeaderBand = new android.view.View(context);\n"
         "            nelliHeaderBand.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite, resourceProvider));\n"
         "            contentView.addView(nelliHeaderBand, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 0, Gravity.TOP));\n"
         "            contentView.addView(nelliChips, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, NELLI_CHIPS_HEIGHT, Gravity.TOP));\n"),
        ("            nelliChipsBaseY = (fragmentSearchField != null ? fragmentSearchField.getTranslationY() : 0f) + dp(SEARCH_FIELD_HEIGHT);\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY);\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n",
         "            nelliChipsBaseY = (fragmentSearchField != null ? fragmentSearchField.getTranslationY() : 0f) + dp(SEARCH_FIELD_HEIGHT);\n"
         "            nelliChips.setTranslationY(nelliChipsBaseY);\n"
         "            totalOffset += dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha();\n"
         "            if (nelliHeaderBand != null) {\n"
         "                // the band runs to whichever is lower of the search field and the chips, and it\n"
         "                // stays there in every state, so nothing scrolls into view above them\n"
         "                int nelliBandHeight = Math.max(0, (int) nelliChipsBaseY + dp(NELLI_CHIPS_HEIGHT));\n"
         "                if (fragmentSearchField != null) {\n"
         "                    nelliBandHeight = Math.max(nelliBandHeight, (int) (fragmentSearchField.getTranslationY() + fragmentSearchField.getHeight()));\n"
         "                }\n"
         "                nelliBandHeight = Math.max(0, nelliBandHeight);\n"
         "                if (nelliHeaderBand.getLayoutParams().height != nelliBandHeight) {\n"
         "                    nelliHeaderBand.getLayoutParams().height = nelliBandHeight;\n"
         "                    nelliHeaderBand.requestLayout();\n"
         "                }\n"
         "                final boolean nelliBandNeeded = nelliChips.getVisibility() == View.VISIBLE || (fragmentSearchField != null && fragmentSearchField.getVisibility() == View.VISIBLE);\n"
         "                nelliHeaderBand.setVisibility(isNelliChatList() && !searchIsShowed && !onlySelect && nelliBandNeeded ? View.VISIBLE : View.GONE);\n"
         "            }\n"),
    ],
)
changes.append("chats: an opaque band behind the chip row so list content clips below the chips")


# 70. the two floating buttons sit over the list, so the last rows could never be scrolled clear
#     of them. Add the buttons' own height to the list's bottom padding on the chat list, taken
#     from the views themselves so it stays right whatever their size.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        } else {\n"
         "            return navigationBarHeight + additionNavigationBarHeight;\n"
         "        }\n"
         "    }",
         "        } else {\n"
         "            int nelliFabExtra = 0;\n"
         "            if (isNelliChatList()) {\n"
         "                if (floatingButton3 != null && floatingButton3.getVisibility() == View.VISIBLE) {\n"
         "                    nelliFabExtra += Math.max(floatingButton3.getHeight(), dp(56)) + dp(16);\n"
         "                }\n"
         "                if (floatingButtonStories != null && floatingButtonStories.getVisibility() == View.VISIBLE) {\n"
         "                    nelliFabExtra += Math.max(floatingButtonStories.getHeight(), dp(40)) + dp(12);\n"
         "                }\n"
         "            }\n"
         "            return navigationBarHeight + additionNavigationBarHeight + nelliFabExtra;\n"
         "        }\n"
         "    }"),
    ],
)
changes.append("chats: list bottom padding clears the floating buttons")


# 71. the archive page is opened as a new fragment and was drawn while it was still being laid
#     out, so it could be caught half-slid with its search field past the edge of the screen and
#     a row shifted out of the page. Hold the page's content invisible until its first layout pass
#     has run, so it is only ever shown complete.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        return fragmentView;\n    }",
         "        // NelliGram: a folder or archive page is shown only after its first layout pass,\n"
         "        // so it can never be caught half laid out while the transition into it runs\n"
         "        if (fragmentView != null && folderId != 0) {\n"
         "            fragmentView.setVisibility(View.INVISIBLE);\n"
         "            fragmentView.post(() -> {\n"
         "                if (fragmentView != null) {\n"
         "                    fragmentView.setVisibility(View.VISIBLE);\n"
         "                }\n"
         "            });\n"
         "        }\n"
         "        return fragmentView;\n    }"),
    ],
)
changes.append("archive page: content shown only after its first layout pass")
