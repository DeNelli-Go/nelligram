#!/usr/bin/env python3
"""NelliGram brand pass, part two.

The first script (.github/00-nelligram-brand.py) is the long one and stays as it is.
This one carries only the patches added after it, so a change here is a small file to
commit. The workflow runs every .github/*brand*.py in sorted order, so 00 applies
first and this file applies on top of it. Anchors are checked the same way: a missing
anchor stops the build instead of shipping a silent no-op.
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
            if new in text:
                changes.append(f"{relpath}: already applied: {new.strip()[:58]}")
                continue
            sys.exit(f"anchor not found in {relpath}: {old[:70]}")
        text = text.replace(old, new)
        changes.append(f"{relpath}: {old.strip()[:58]} -> {new.strip()[:58]}")
    p.write_text(text, encoding="utf-8")


# 73. the tab pager positions its two pages by translation, page 0 at 0 and the neighbour at
#     one page width, and it clips its children. A transition that is interrupted can leave the
#     pair part way, which shows as a sliver of the next page at the edge. When the pager comes
#     to rest, put the pages back where they belong, moving the neighbour only if it is partly
#     on screen, and always to the side it already leans to.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("        if (optionalTabsPending) {\n"
         "            // the pager is still ending its scroll: the pages swap after that\n"
         "            optionalTabsPending = false;\n"
         "            AndroidUtilities.runOnUIThread(this::checkOptionalTabs);\n"
         "        }",
         "        if (optionalTabsPending) {\n"
         "            // the pager is still ending its scroll: the pages swap after that\n"
         "            optionalTabsPending = false;\n"
         "            AndroidUtilities.runOnUIThread(this::checkOptionalTabs);\n"
         "        }\n"
         "        // NelliGram: snap the pages back to exact positions when the pager rests, so an\n"
         "        // interrupted transition cannot leave a sliver of the next page showing\n"
         "        if (viewPager != null) {\n"
         "            final View[] nelliPages = viewPager.getViewPages();\n"
         "            if (nelliPages != null && nelliPages[0] != null) {\n"
         "                final int nelliPageWidth = nelliPages[0].getMeasuredWidth();\n"
         "                nelliPages[0].setTranslationX(0f);\n"
         "                if (nelliPages[1] != null && nelliPageWidth > 0) {\n"
         "                    final float nelliNeighbourX = nelliPages[1].getTranslationX();\n"
         "                    if (nelliNeighbourX > -nelliPageWidth && nelliNeighbourX < nelliPageWidth) {\n"
         "                        nelliPages[1].setTranslationX(nelliNeighbourX >= 0 ? nelliPageWidth : -nelliPageWidth);\n"
         "                    }\n"
         "                }\n"
         "            }\n"
         "        }"),
    ],
)
changes.append("tabs: pager pages snap to exact positions when the pager rests")


# 75. the chat list draws into its own padding because it is created with clipToPadding(false),
#     and that padding is exactly the strip where the search field and the chips sit, so rows
#     were legible through the search bar and above the chips. Clip the chat list's content at
#     the padding edge instead. This is the mechanism that was missing in 69, 72 and the band:
#     covering the strip with a view could never stop the list drawing into it.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("            viewPage.listView.setClipToPadding(false);\n",
         "            // NelliGram: clip the chat list at the header's padding edge, so its rows\n"
         "            // cannot be drawn in the strip where the search field and the chips sit\n"
         "            viewPage.listView.setClipToPadding(isNelliChatList());\n"),
    ],
)
changes.append("chats: the list clips its content at the header edge instead of drawing into it")


# 76. the chat list header still collapsed on scroll: nelliSetHeaderHide slides the search field
#     up and fades it and the chips out, which leaves a dead band where the bar was, pushes the
#     chips down away from the list's padding line, and lets a row show above them. WhatsApp's
#     chat list header never collapses, so pin it: the hide factor stays at zero and the search
#     bar and chips are always in place.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private void nelliSetHeaderHide(float h) {\n"
         "        if (h < 0f) h = 0f;\n",
         "    private void nelliSetHeaderHide(float h) {\n"
         "        // NelliGram: the chat list header is fixed. The search bar and the chips never\n"
         "        // slide away, so there is no collapsed state to line the list up with.\n"
         "        h = 0f;\n"
         "        if (h < 0f) h = 0f;\n"),
    ],
)
changes.append("chats: the header no longer collapses on scroll - search bar and chips stay put")

# 77. the build number in the Updates title was a bisect aid from build 67. It has done its job
#     and belongs out of the interface.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    [
        ("        final int b = buildNo();\n"
         "        return b > 0 ? \"Updates b\" + b : \"Updates\";",
         "        return \"Updates\";"),
    ],
)
changes.append("Updates tab: title no longer shows the build number")


# 78. the adapter paints every list cell with the window background, and on the Updates tab that
#     colour is a green block that the story strip carries across its whole width, so the strip
#     reads as a large empty green rectangle beside the two circles. Give the strip a transparent
#     background so it sits on the list like the channel rows do.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    [
        ("            final LinearLayout row = (LinearLayout) scroll.getChildAt(0);\n",
         "            // NelliGram: no cell background here - the adapter's window colour showed as\n"
         "            // an empty green block beside the circles\n"
         "            view.setBackground(null);\n"
         "            final LinearLayout row = (LinearLayout) scroll.getChildAt(0);\n"),
    ],
)
changes.append("Updates tab: the story strip no longer paints a background block beside the circles")

# 79. the tab bar is a blurred glass drawable, so chat rows and timestamps stay legible through
#     it. Make it a solid bar in the window colour.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("        tabsView.setBackground(tabsViewBackground);\n",
         "        tabsView.setBackground(tabsViewBackground);\n"
         "        // NelliGram: a solid tab bar, so rows do not show through behind it\n"
         "        tabsView.setBackgroundColor(getThemedColor(Theme.key_windowBackgroundWhite));\n"),
    ],
)
changes.append("tabs: the bottom bar is solid, rows no longer show through it")


# 80. the two floating buttons sat high enough to cover timestamps and unread badges on the rows
#     underneath. Shrink both and pull them down towards the tab bar, so they still float but take
#     far less of the list: the chat button 56 -> 46 with its margin 36 -> 20, the AI button
#     48 -> 40 with its margin 104 -> 74 so it stays just above the smaller chat button.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(56, 56, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 36));",
         "((android.view.ViewGroup) fragmentView).addView(nelliFab, LayoutHelper.createFrame(46, 46, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 14, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 20));"),
        ("((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(48, 48, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 20, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 104));",
         "((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(40, 40, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 74));"),
    ],
)
changes.append("chats: smaller floating buttons, pulled down towards the tab bar")


# 81. two things the fixed header still needed:
#     a) the search field was still translated by scrollYOffset in the draw pass, so it slid up
#        out of view as soon as the list scrolled, which is the blank band and the row left
#        sitting behind the chips. Pin it.
#     b) the connection state was written into the action bar title, so the Chats header turned
#        into "Waiting for network" / "Connecting". The tabs keep their own title.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                    fragmentSearchField.setTranslationY(lerp(\n"
         "                        scrollYOffset + tabsYOffset + storiesOverscroll - dp(4),\n"
         "                        -dp(SEARCH_FIELD_HEIGHT + (hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0)),\n"
         "                        searchAnimationProgress\n"
         "                    ));",
         "                    // NelliGram: the search bar stays where it is - the header never\n"
         "                    // slides away, so the list is not left with a blank band above it\n"
         "                    fragmentSearchField.setTranslationY(lerp(\n"
         "                        -dp(4),\n"
         "                        -dp(SEARCH_FIELD_HEIGHT + (hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0)),\n"
         "                        searchAnimationProgress\n"
         "                    ));"),
    ],
)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java",
    [
        ("        currentConnectionState = ConnectionsManager.getInstance(currentAccount).getConnectionState();\n"
         "        if (currentConnectionState == ConnectionsManager.ConnectionStateWaitingForNetwork) {",
         "        currentConnectionState = ConnectionsManager.getInstance(currentAccount).getConnectionState();\n"
         "        // NelliGram: the tab screens keep their own titles; the connection state does not\n"
         "        // take over the header there\n"
         "        if (!mainFragmentsStack.isEmpty() && mainFragmentsStack.get(mainFragmentsStack.size() - 1) instanceof MainTabsActivity) {\n"
         "            return;\n"
         "        }\n"
         "        if (currentConnectionState == ConnectionsManager.ConnectionStateWaitingForNetwork) {"),
    ],
)
changes.append("chats: search bar pinned in place, connection state no longer takes over the title")


# 82. the green block beside the story circles: the strip cell was made transparent in 77, and the
#     block stayed, so it was never the cell's own colour - it is the page background
#     (key_windowBackgroundGray) showing through a transparent cell while the channel rows below
#     paint key_windowBackgroundWhite. Give the cell the same colour the rows use.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    [
        ("            // NelliGram: no cell background here - the adapter's window colour showed as\n"
         "            // an empty green block beside the circles\n"
         "            view.setBackground(null);\n",
         "            // NelliGram: paint the cell the same colour the channel rows use. Leaving it\n"
         "            // transparent showed the page's windowBackgroundGray through it, which is the\n"
         "            // block that was sitting beside the circles\n"
         "            view.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));\n"),
    ],
)

# 83. a thin line under the header while the connection is down, instead of the title turning into
#     "Waiting for network". LaunchActivity already receives the connection notification, so it
#     pushes the state to the tab screen.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("    @Override\n    public void didReceivedNotification(int id, int account, Object... args) {",
         "    private android.widget.TextView nelliNetBanner;\n"
         "\n"
         "    // NelliGram: the connection state is a thin line under the header, shown only while it\n"
         "    // is not up. It is created on demand so it costs nothing when the network is fine.\n"
         "    public void nelliShowConnectionState(int state) {\n"
         "        if (contentView == null) {\n"
         "            return;\n"
         "        }\n"
         "        if (nelliNetBanner == null) {\n"
         "            nelliNetBanner = new android.widget.TextView(getContext());\n"
         "            nelliNetBanner.setTextSize(android.util.TypedValue.COMPLEX_UNIT_DIP, 11);\n"
         "            nelliNetBanner.setGravity(android.view.Gravity.CENTER_VERTICAL);\n"
         "            nelliNetBanner.setPadding(org.telegram.messenger.AndroidUtilities.dp(16), 0, org.telegram.messenger.AndroidUtilities.dp(16), 0);\n"
         "            nelliNetBanner.setBackgroundColor(getThemedColor(org.telegram.ui.ActionBar.Theme.key_windowBackgroundWhite));\n"
         "            nelliNetBanner.setTextColor(getThemedColor(org.telegram.ui.ActionBar.Theme.key_windowBackgroundWhiteGrayText));\n"
         "            nelliNetBanner.setVisibility(android.view.View.GONE);\n"
         "            contentView.addView(nelliNetBanner, org.telegram.ui.Components.LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, 20, android.view.Gravity.TOP | android.view.Gravity.FILL_HORIZONTAL, 0, org.telegram.ui.ActionBar.ActionBar.getCurrentActionBarHeight(), 0, 0));\n"
         "        }\n"
         "        final boolean show = state == org.telegram.tgnet.ConnectionsManager.ConnectionStateWaitingForNetwork\n"
         "                || state == org.telegram.tgnet.ConnectionsManager.ConnectionStateConnecting\n"
         "                || state == org.telegram.tgnet.ConnectionsManager.ConnectionStateConnectingToProxy;\n"
         "        nelliNetBanner.setVisibility(show ? android.view.View.VISIBLE : android.view.View.GONE);\n"
         "        if (show) {\n"
         "            nelliNetBanner.setText(state == org.telegram.tgnet.ConnectionsManager.ConnectionStateWaitingForNetwork ? \"Waiting for network\"\n"
         "                    : (state == org.telegram.tgnet.ConnectionsManager.ConnectionStateConnecting ? \"Connecting\" : \"Connecting to proxy\"));\n"
         "        }\n"
         "    }\n"
         "\n"
         "    @Override\n    public void didReceivedNotification(int id, int account, Object... args) {"),
    ],
)

# 84. send that state to the tab screen instead of letting the title change
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java",
    [
        ("        if (!mainFragmentsStack.isEmpty() && mainFragmentsStack.get(mainFragmentsStack.size() - 1) instanceof MainTabsActivity) {\n"
         "            return;\n"
         "        }\n",
         "        // NelliGram: the tab screen is not always the top of the stack - the page shown\n"
         "        // inside it can be the last fragment - so look for it anywhere in the stack.\n"
         "        // Wherever it is, the tab screen keeps its own title and shows the connection\n"
         "        // state as a line under the header instead.\n"
         "        MainTabsActivity nelliTabs = null;\n"
         "        for (int a = mainFragmentsStack.size() - 1; a >= 0; a--) {\n"
         "            if (mainFragmentsStack.get(a) instanceof MainTabsActivity) {\n"
         "                nelliTabs = (MainTabsActivity) mainFragmentsStack.get(a);\n"
         "                break;\n"
         "            }\n"
         "        }\n"
         "        if (nelliTabs != null) {\n"
         "            nelliTabs.nelliShowConnectionState(currentConnectionState);\n"
         "            return;\n"
         "        }\n"),
    ],
)
changes.append("updates: story strip cell matches the rows; tabs: thin connection line under the header")


# 85. the pin in 79 went into the wrong branch. On a phone the right sliding container always
#     holds a fragment, so the first branch is the one that runs, and it still added the scroll
#     offset - which is why the search bar kept sliding away. Pin that branch too.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                    fragmentSearchField.setTranslationY(lerp(scrollYOffset + tabsYOffset, -dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0), rightSlidingProgress) + getSearchFieldAdditionOffset());",
         "                    // NelliGram: no scroll offset here either - the bar stays put\n"
         "                    fragmentSearchField.setTranslationY(lerp(tabsYOffset, -dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0), rightSlidingProgress) + getSearchFieldAdditionOffset());"),
    ],
)

# 86. skipping the title write was not enough: the overlay had already been set once during
#     startup, before the tab screen was in the stack, and it stayed on the action bar. Clear it
#     explicitly whenever the tabs are showing.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java",
    [
        ("        if (nelliTabs != null) {\n"
         "            nelliTabs.nelliShowConnectionState(currentConnectionState);\n"
         "            return;\n"
         "        }\n",
         "        if (nelliTabs != null) {\n"
         "            nelliTabs.nelliShowConnectionState(currentConnectionState);\n"
         "            actionBarLayout.setTitleOverlayText(null, 0, null);\n"
         "            return;\n"
         "        }\n"),
    ],
)
changes.append("chats: search bar pinned in the branch that actually runs; tabs: title overlay cleared")


# 87. the green tint behind the chat and Contacts headers and the green blob under the Chats
#     badge are both windowBackgroundGray. Every bundled theme carries its own value and the
#     theme wins over the java table, so set it in the theme files themselves: the page
#     background becomes the same near-black the lists use, and the tint and the blob go with it.
import re as _re
for _t in sorted((root / "TMessagesProj/src/main/assets").glob("*.attheme")):
    _txt = _t.read_text(encoding="utf-8", errors="ignore")
    _new, _n = _re.subn(r"(?m)^windowBackgroundGray=-?\d+$", "windowBackgroundGray=-16777216", _txt)
    if _n:
        _t.write_text(_new, encoding="utf-8")
        changes.append(f"{_t.name}: windowBackgroundGray -> black")

# 88. one tagged line per draw of the chat list while it is scrolled, so the next recording
#     answers the search-field question from logcat instead of from our reading of frames.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                    fragmentSearchField.setTranslationY(lerp(tabsYOffset, -dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0), rightSlidingProgress) + getSearchFieldAdditionOffset());",
         "                    fragmentSearchField.setTranslationY(lerp(tabsYOffset, -dp(hasStories ? DialogStoriesCell.HEIGHT_IN_DP : 0), rightSlidingProgress) + getSearchFieldAdditionOffset());\n"
         "                    if (scrollYOffset != 0 || tabsYOffset != 0) {\n"
         "                        android.util.Log.d(\"NelliField\", \"scroll=\" + scrollYOffset + \" tabs=\" + tabsYOffset + \" ty=\" + fragmentSearchField.getTranslationY() + \" alpha=\" + fragmentSearchField.getAlpha());\n"
         "                    }"),
    ],
)
changes.append("chats: page background black in every theme; tagged NelliField log while scrolling")


# 89. three header items in one pass:
#     a) the chip strip can be left parked on his folders, which reads as "the chips are wrong".
#        On the first build of this screen in the process it starts at All; after that his own
#        choice is kept.
#     b) the NelliField line also goes to a file in the app's own storage, so the answer survives
#        without logcat.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private FilterTabsView filterTabsView;",
         "    private FilterTabsView filterTabsView;\n"
         "    // NelliGram: first build of this screen in the process, and the last field position written\n"
         "    private static boolean nelliChipsResetDone;\n"
         "    private static float nelliLastLoggedTy = Float.NaN;"),
        ("            filterTabsView.setVisibility(View.GONE);\n"
         "            canShowFilterTabsView = false;",
         "            // NelliGram: cold start begins at All, so the strip is never left parked on the\n"
         "            // folders; later visits keep whatever he picked\n"
         "            if (!nelliChipsResetDone) {\n"
         "                nelliChipsResetDone = true;\n"
         "                filterTabsView.post(() -> {\n"
         "                    final FilterTabsView.Tab nelliFirstTab = filterTabsView.getTab(0);\n"
         "                    if (nelliFirstTab != null) {\n"
         "                        filterTabsView.scrollToTab(nelliFirstTab, 0);\n"
         "                    }\n"
         "                });\n"
         "            }\n"
         "            filterTabsView.setVisibility(View.GONE);\n"
         "            canShowFilterTabsView = false;"),
        ("                        android.util.Log.d(\"NelliField\", \"scroll=\" + scrollYOffset + \" tabs=\" + tabsYOffset + \" ty=\" + fragmentSearchField.getTranslationY() + \" alpha=\" + fragmentSearchField.getAlpha());",
         "                        android.util.Log.d(\"NelliField\", \"scroll=\" + scrollYOffset + \" tabs=\" + tabsYOffset + \" ty=\" + fragmentSearchField.getTranslationY() + \" alpha=\" + fragmentSearchField.getAlpha());\n"
         "                        final float nelliTy = fragmentSearchField.getTranslationY();\n"
         "                        if (nelliTy != nelliLastLoggedTy) {\n"
         "                            nelliLastLoggedTy = nelliTy;\n"
         "                            try {\n"
         "                                final java.io.File nelliLog = new java.io.File(org.telegram.messenger.ApplicationLoader.applicationContext.getFilesDir(), \"nelligram-field.log\");\n"
         "                                final java.io.FileOutputStream nelliOut = new java.io.FileOutputStream(nelliLog, true);\n"
         "                                nelliOut.write((\"scroll=\" + scrollYOffset + \" tabs=\" + tabsYOffset + \" ty=\" + nelliTy + \"\\n\").getBytes());\n"
         "                                nelliOut.close();\n"
         "                            } catch (Throwable ignore) {\n"
         "                            }\n"
         "                        }"),
    ],
)
changes.append("chats: chip strip starts at All on cold start; NelliField also written to nelligram-field.log")


# 90. the square-pattern chat background: the theme's accent carries a pattern mask, and the
#     wallpaper is built from it. Drop the mask so the background is the plain colour the theme
#     asks for, with no translucent squares over the messages.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ActionBar/Theme.java",
    [
        ("            if (accent != null && !TextUtils.isEmpty(accent.patternSlug)) {\n"
         "                final WallpaperBitmapHolder holder = WallpaperMaskStore.loadLocal(accent.patternSlug);\n"
         "                accentMask = holder != null ? holder.bitmap : null;\n"
         "            }\n",
         "            // NelliGram: no pattern mask on the chat background - the large translucent\n"
         "            // squares came from the theme's pattern, not from the wallpaper colour\n"
         "            accentMask = null;\n"),
    ],
)
changes.append("chat: plain background, no pattern mask")


# 91. the Nelli AI button sits where he wants it, above the footer beside the new-chat button,
#     but it covered the last row's timestamp while the list moved. Keep its place, change its
#     behaviour: it hides while the list is scrolling and comes back half a second after it stops.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("    private static float nelliLastLoggedTy = Float.NaN;",
         "    private static float nelliLastLoggedTy = Float.NaN;\n"
         "    // NelliGram: the AI button hides while the list scrolls, so it stops covering timestamps\n"
         "    private View nelliAiFabView;\n"
         "    private float nelliLastScrollOffset = -1f;\n"
         "    private final Runnable nelliShowAiFab = () -> {\n"
         "        if (nelliAiFabView != null) {\n"
         "            nelliAiFabView.setVisibility(View.VISIBLE);\n"
         "        }\n"
         "    };"),
        ("        ((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(40, 40, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 74));",
         "        ((android.view.ViewGroup) fragmentView).addView(nelliAiFab, LayoutHelper.createFrame(40, 40, Gravity.BOTTOM | Gravity.RIGHT, 0, 0, 16, DialogsActivity.MAIN_TABS_HEIGHT + AndroidUtilities.navigationBarHeight + 74));\n"
         "        nelliAiFabView = nelliAiFab;"),
        ("                    if (scrollYOffset != 0 || tabsYOffset != 0) {",
         "                    if (nelliAiFabView != null && scrollYOffset != nelliLastScrollOffset) {\n"
         "                        nelliLastScrollOffset = scrollYOffset;\n"
         "                        nelliAiFabView.setVisibility(View.GONE);\n"
         "                        AndroidUtilities.cancelRunOnUIThread(nelliShowAiFab);\n"
         "                        AndroidUtilities.runOnUIThread(nelliShowAiFab, 500);\n"
         "                    }\n"
         "                    if (scrollYOffset != 0 || tabsYOffset != 0) {"),
    ],
)
changes.append("chats: Nelli AI button hides while the list scrolls, returns after it stops")


# 92. branding: the About line is built from this string, so it read "Telegram for Android".
patch(
    "TMessagesProj/src/main/res/values/strings.xml",
    [
        ('<string name="TelegramVersion">Telegram for Android %1$s</string>',
         '<string name="TelegramVersion">NelliGram %1$s</string>'),
    ],
)
changes.append("about: NelliGram instead of Telegram for Android")


# 93. three things the list top and the About line still needed.
#     a) the list's top inset is taken from the bottom of the chip strip, so the dead gap between
#        the search bar and the chips closes and no row is left sliced behind the chips;
#     b) the list gets bottom padding so nothing sits under the Nelli AI button at rest;
#     c) the About line is composed with our own name and our own code instead of upstream's.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        nelliAiFabView = nelliAiFab;",
         "        nelliAiFabView = nelliAiFab;\n"
         "        // NelliGram: the list begins exactly where the chip strip ends, and leaves room at the\n"
         "        // bottom for the floating buttons, so no row is sliced above the chips and none sits\n"
         "        // under the buttons at rest\n"
         "        final RecyclerListView nelliList = viewPages != null && viewPages.length > 0 && viewPages[0] != null ? viewPages[0].listView : null;\n"
         "        if (nelliList != null && filterTabsView != null) {\n"
         "            filterTabsView.post(() -> {\n"
         "                if (nelliList == null || filterTabsView == null) {\n"
         "                    return;\n"
         "                }\n"
         "                final int nelliTop = (int) (filterTabsView.getY() + filterTabsView.getHeight());\n"
         "                final int nelliBottom = Math.max(nelliList.getPaddingBottom(), AndroidUtilities.dp(64));\n"
         "                if (nelliTop > 0 && (nelliList.getPaddingTop() != nelliTop || nelliList.getPaddingBottom() != nelliBottom)) {\n"
         "                    nelliList.setPadding(nelliList.getPaddingLeft(), nelliTop, nelliList.getPaddingRight(), nelliBottom);\n"
         "                }\n"
         "            });\n"
         "        }"),
    ],
)
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/SettingsActivity.java",
    [
        ('            return formatString(R.string.TelegramVersion, String.format(Locale.US, "v%s (%d)\\n%s", pInfo.versionName, code, abi));',
         '            final long nelliCode = Build.VERSION.SDK_INT >= 28 ? pInfo.getLongVersionCode() : pInfo.versionCode;\n'
         '            return formatString(R.string.TelegramVersion, String.format(Locale.US, "1.0 (%d)\\n%s", nelliCode, abi));'),
    ],
)
changes.append("chats: list inset at the chip strip and bottom room for the buttons; about: our own name and code")


# 94. the rest of the visible branding: the two Settings rows that carry the old name, and the
#     share sheet title, which is a separate string from the app label.
patch(
    "TMessagesProj/src/main/res/values/strings.xml",
    [
        ('<string name="TelegramFaq">Telegram FAQ</string>',
         '<string name="TelegramFaq">NelliGram FAQ</string>'),
        ('<string name="TelegramFeatures">Telegram Features</string>',
         '<string name="TelegramFeatures">NelliGram Features</string>'),
    ],
)
changes.append("settings: NelliGram FAQ and NelliGram Features instead of Telegram")


# 95. the four Settings rows that sell Telegram's own paid products cannot work in this fork, so
#     they are hidden rather than renamed: a "NelliGram Premium" label would imply we take the money.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/SettingsActivity.java",
    [
        ('            items.add(SettingCell.Factory.of(11, 0xFFB659FF, 0xFF617CFF, R.drawable.settings_premium, getString(R.string.TelegramPremium)));',
         '            // NelliGram: Telegram Premium hidden - the subscription cannot work in a fork'),
        ('            items.add(SettingCell.Factory.of(12, 0xFFEFA612, 0xFFE77512, R.drawable.settings_stars, getString(R.string.TelegramStars), null, c.balanceAvailable() && balance > 0 ? StarsIntroActivity.formatStarsAmount(c.getBalance(), 0.85f, \' \') : ""));',
         '            // NelliGram: Telegram Stars hidden - the balance is Telegram\'s, not ours'),
        ('            items.add(SettingCell.Factory.of(15, 0xFFF45255, 0xFFDF3955, R.drawable.settings_business, getString(R.string.TelegramBusiness)));',
         '            // NelliGram: Telegram Business hidden - it cannot work in a fork'),
        ('            items.add(SettingCell.Factory.of(16, 0xFFF38B31, 0xFFE26314, R.drawable.settings_gift, getString(R.string.SendAGift)));',
         '            // NelliGram: Send a Gift hidden - it spends Telegram Stars'),
    ],
)
changes.append("settings: Premium, Stars, Business and Send a Gift hidden")


# 96. the strip band again, with a different painter in mind: the cell was painted with
#     windowBackgroundWhite and the band survived, which means that colour is the band. Paint the
#     cell with the page colour instead - the same one the list and the page behind it use.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/NelliGramUpdatesActivity.java",
    [
        ("            view.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));",
         "            view.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));"),
    ],
)
changes.append("updates: story strip cell uses the page colour, not the window colour")


# 97. the last places a user can read the old name: the notification fallbacks (a hidden chat, a
#     secret chat and the generic notification name all read "Telegram") and the beta app name.
#     The remaining strings that mention Telegram in a sentence are about Telegram's own services
#     and are left alone.
patch(
    "TMessagesProj/src/main/res/values/strings.xml",
    [
        ('<string name="NotificationHiddenName">Telegram</string>',
         '<string name="NotificationHiddenName">NelliGram</string>'),
        ('<string name="NotificationHiddenChatName">Telegram</string>',
         '<string name="NotificationHiddenChatName">NelliGram</string>'),
        ('<string name="SecretChatName">Telegram</string>',
         '<string name="SecretChatName">NelliGram</string>'),
        ('<string name="MapPreviewProviderTelegram">Telegram</string>',
         '<string name="MapPreviewProviderTelegram">NelliGram</string>'),
        ('<string name="AppNameBeta">Telegram Beta</string>',
         '<string name="AppNameBeta">NelliGram Beta</string>'),
    ],
)
changes.append("notifications: hidden, hidden chat and secret chat names read NelliGram")


# 98. "Summarise my unread chats" now sends the app's own unread summary to the bot, because a bot
#     cannot see the user's chats. Ten most recent unread, muted and archived skipped, one line per
#     chat as "chat | sender | snippet" after a "/unread" marker line.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                sendNelliAiPrompt(prompt);",
         "                if (\"Summarise my unread chats\".equals(prompt)) {\n"
         "                    sendNelliAiPrompt(nelliUnreadSummary());\n"
         "                } else {\n"
         "                    sendNelliAiPrompt(prompt);\n"
         "                }"),
        ("    private void sendNelliAiPrompt(String prompt) {",
         "    // NelliGram: the unread summary the bot cannot build itself\n"
         "    private String nelliUnreadSummary() {\n"
         "        final StringBuilder sb = new StringBuilder();\n"
         "        int totalUnread = 0;\n"
         "        int mutedUnread = 0;\n"
         "        final int now = (int) (System.currentTimeMillis() / 1000);\n"
         "        int added = 0;\n"
         "        final java.util.ArrayList<TLRPC.Dialog> all = new java.util.ArrayList<>(getMessagesController().dialogsServerOnly);\n"
         "        for (int a = 0; a < all.size() && added < 10; a++) {\n"
         "            final TLRPC.Dialog dialog = all.get(a);\n"
         "            if (dialog == null || dialog.id == 0 || dialog.folder_id == 1) {\n"
         "                continue;\n"
         "            }\n"
         "            // NelliGram: secret chats never leave the device\n"
         "            if (org.telegram.messenger.DialogObject.isEncryptedDialog(dialog.id)) {\n"
         "                continue;\n"
         "            }\n"
         "            if (dialog.unread_count <= 0 && !dialog.unread_mark) {\n"
         "                continue;\n"
         "            }\n"
         "            totalUnread++;\n"
         "            // NelliGram: muted chats are counted but never sent - their previews are a wider\n"
         "            // disclosure than he agreed to\n"
         "            if (dialog.notify_settings != null && dialog.notify_settings.mute_until > now) {\n"
         "                mutedUnread++;\n"
         "                continue;\n"
         "            }\n"
         "            String name = \"\";\n"
         "            String sender = \"\";\n"
         "            if (dialog.id > 0) {\n"
         "                final TLRPC.User u = getMessagesController().getUser(dialog.id);\n"
         "                if (u != null) {\n"
         "                    name = org.telegram.messenger.ContactsController.formatName(u.first_name, u.last_name);\n"
         "                    sender = name;\n"
         "                }\n"
         "            } else {\n"
         "                final TLRPC.Chat c = getMessagesController().getChat(-dialog.id);\n"
         "                if (c != null) {\n"
         "                    name = c.title;\n"
         "                }\n"
         "            }\n"
         "            String snippet = \"\";\n"
         "            final java.util.ArrayList<org.telegram.messenger.MessageObject> mos = getMessagesController().dialogMessage.get(dialog.id);\n"
         "            final org.telegram.messenger.MessageObject mo = mos != null && !mos.isEmpty() ? mos.get(0) : null;\n"
         "            if (mo != null && mo.messageOwner != null) {\n"
         "                final TLRPC.Message last = mo.messageOwner;\n"
         "                if (last.from_id != null && last.from_id.user_id != 0) {\n"
         "                    final TLRPC.User su = getMessagesController().getUser(last.from_id.user_id);\n"
         "                    if (su != null) {\n"
         "                        sender = org.telegram.messenger.ContactsController.formatName(su.first_name, su.last_name);\n"
         "                    }\n"
         "                }\n"
         "                if (last.message != null) {\n"
         "                    snippet = last.message.replace('\\n', ' ');\n"
         "                }\n"
         "            }\n"
         "            if (snippet.length() > 120) {\n"
         "                snippet = snippet.substring(0, 120);\n"
         "            }\n"
         "            if (name == null) {\n"
         "                name = \"\";\n"
         "            }\n"
         "            if (sender == null) {\n"
         "                sender = \"\";\n"
         "            }\n"
         "            sb.append('\\n').append(name).append(\" | \").append(sender).append(\" | \").append(snippet);\n"
         "            added++;\n"
         "        }\n"
         "        return \"/unread \" + totalUnread + \" muted \" + mutedUnread + \" shown \" + added + sb;\n"
         "    }\n"
         "\n"
         "    private void sendNelliAiPrompt(String prompt) {"),
    ],
)
changes.append("nelli ai: summarise my unread chats sends a /unread summary to the bot")


# 99. if the bot is not in his dialog list yet, the old path opened it and sent nothing, which made
#     the first tap look broken. Open it, then try to resolve and send; say so if it cannot.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        final TLRPC.User user = getMessagesController().getUser(bot);\n"
         "        if (user == null) {\n"
         "            getMessagesController().openByUserName(bot, DialogsActivity.this, 0);\n"
         "            return;\n"
         "        }",
         "        TLRPC.User user = getMessagesController().getUser(bot);\n"
         "        if (user == null) {\n"
         "            // NelliGram: no dialog entry yet - open the bot, then send once it resolves\n"
         "            getMessagesController().openByUserName(bot, DialogsActivity.this, 0);\n"
         "            AndroidUtilities.runOnUIThread(() -> {\n"
         "                final TLRPC.User late = getMessagesController().getUser(bot);\n"
         "                if (late != null) {\n"
         "                    final org.telegram.messenger.SendMessagesHelper.SendMessageParams lateParams = new org.telegram.messenger.SendMessagesHelper.SendMessageParams();\n"
         "                    lateParams.message = prompt;\n"
         "                    lateParams.peer = late.id;\n"
         "                    org.telegram.messenger.SendMessagesHelper.getInstance(currentAccount).sendMessage(lateParams);\n"
         "                } else {\n"
         "                    BulletinFactory.of(DialogsActivity.this).createSimpleBulletin(R.raw.info, \"Nelli AI is not reachable yet - try again in a moment\").show();\n"
         "                }\n"
         "            }, 1500);\n"
         "            return;\n"
         "        }"),
    ],
)
changes.append("nelli ai: first tap sends once the bot resolves, and says so if it cannot")


# 101. the overflow menu on the chat list repeated the footer: Contacts and Calls are both one tap
#     away on the tab bar, so they come out of the menu. Day Mode, New Group, Saved Messages and
#     Settings stay.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        io.addGap();\n"
         "        io.add(R.drawable.msg_contacts, getString(R.string.Contacts), () -> {\n"
         "            presentFragment(new ContactsActivity(null));\n"
         "        });\n"
         "        io.add(R.drawable.msg_calls, getString(R.string.Calls), () -> {\n"
         "            presentFragment(new CallLogActivity());\n"
         "        });\n"
         "        io.addGap();\n",
         "        // NelliGram: Contacts and Calls live on the footer, so the menu does not repeat them\n"),
    ],
)
changes.append("menu: Contacts and Calls removed, they are on the footer")


# 102. the header band: the search bar fades out on scroll and its height stayed reserved, leaving an
#     empty strip above the chips. Reclaim the height as it fades - the chips move up by the same
#     amount and the list's top padding follows them - so nothing is left above the first row.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("        fragmentSearchField.setAlpha(alpha);\n"
         "        fragmentSearchField.setVisibility(alpha > 0 ? View.VISIBLE : View.GONE);",
         "        fragmentSearchField.setAlpha(alpha);\n"
         "        fragmentSearchField.setVisibility(alpha > 0 ? View.VISIBLE : View.GONE);\n"
         "        // NelliGram: reclaim the faded search bar's height, so no band is left above the chips\n"
         "        if (isNelliChatList() && viewPages != null) {\n"
         "            final int nelliCollapse = (int) ((1f - alpha) * dp(SEARCH_FIELD_HEIGHT));\n"
         "            if (filterTabsView != null) {\n"
         "                filterTabsView.setTranslationY(-nelliCollapse);\n"
         "            }\n"
         "            for (int a = 0; a < viewPages.length; a++) {\n"
         "                final DialogsRecyclerView nelliLv = viewPages[a] != null ? viewPages[a].listView : null;\n"
         "                if (nelliLv == null) {\n"
         "                    continue;\n"
         "                }\n"
         "                final int nelliWant = Math.max(0, nelliBaseTopPadding - nelliCollapse);\n"
         "                if (nelliLv.getPaddingTop() != nelliWant) {\n"
         "                    nelliLv.setPadding(nelliLv.getPaddingLeft(), nelliWant, nelliLv.getPaddingRight(), nelliLv.getPaddingBottom());\n"
         "                }\n"
         "            }\n"
         "        }"),
    ],
)

# 103. the footer band: 64dp of list bottom padding was more than the buttons need, so it read as an
#     empty strip between the last row and the tab bar. Halve it.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                final int nelliBottom = Math.max(nelliList.getPaddingBottom(), AndroidUtilities.dp(64));",
         "                final int nelliBottom = Math.max(nelliList.getPaddingBottom(), AndroidUtilities.dp(24));"),
    ],
)
changes.append("chats: header band reclaimed as the search bar fades; footer band halved")


# 104. the tab badge was sized for two digits, so 439 was wider than its pill and ran over the icon.
#     Three digits and up get a smaller glyph and tighter side padding, so the pill stays inside the
#     space the label gives it.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/MainTabsActivity.java",
    [
        ("            textPaint.setTextSize(AndroidUtilities.dpf2(11));\n"
         "            textPaint.setTypeface(AndroidUtilities.bold());\n"
         "            counterWidth = Math.max(dp(HEIGHT_DP - 10), textPaint.measureText(this.count)) + dp(10);",
         "            // NelliGram: three-digit counts get a smaller glyph and tighter padding, so the\n"
         "            // badge stays inside its space instead of running over the icon\n"
         "            textPaint.setTextSize(AndroidUtilities.dpf2(count >= 100 ? 9 : 11));\n"
         "            textPaint.setTypeface(AndroidUtilities.bold());\n"
         "            counterWidth = Math.max(dp(HEIGHT_DP - 10), textPaint.measureText(this.count)) + dp(count >= 100 ? 6 : 10);"),
    ],
)
changes.append("tabs: badge shrinks for three-digit counts")


# 105. the list inset was arithmetic: the action bar plus a fixed search height plus the chip
#     strip, which only lines up while the header sits exactly where the sum assumes. The archived
#     row showed the error first - at rest it drew a full row starting above the chips and lost its
#     lower half behind them, and once the header collapsed the first chat row did the same. Take
#     the inset from where the chips actually are on screen instead, so the list always begins at
#     the strip's lower edge whatever the header is doing.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("            if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "                t += (int) (dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha());\n"
         "                additionalPadding += (int) (dp(NELLI_CHIPS_HEIGHT) * nelliChips.getAlpha());\n"
         "            }",
         "            if (nelliChips != null && nelliChips.getVisibility() == View.VISIBLE) {\n"
         "                // NelliGram: measured from the strip itself, not assumed from the header's\n"
         "                // height, so the list starts at the strip's lower edge in every state and no\n"
         "                // row - the archived one included - can be drawn behind it\n"
         "                final int[] nelliChipPos = new int[2];\n"
         "                nelliChips.getLocationInWindow(nelliChipPos);\n"
         "                final int[] nelliSelfPos = new int[2];\n"
         "                getLocationInWindow(nelliSelfPos);\n"
         "                final int nelliChipsBottom = nelliChipPos[1] + nelliChips.getHeight() - nelliSelfPos[1];\n"
         "                if (nelliChipsBottom > 0 && nelliChipsBottom != t) {\n"
         "                    additionalPadding += nelliChipsBottom - t;\n"
         "                    t = nelliChipsBottom;\n"
         "                }\n"
         "            }"),
    ],
)
changes.append("chats: list inset measured from the chip strip, so the archived row sits below it")


# 106. a photo box with nothing in it yet drew the progress glyph on its own, and at that size the
#     glyph reads as a broken cross in an empty black box - no size, no progress, nothing that says
#     the picture is on its way. Draw the state ourselves: a ring while the file is coming down, a
#     download arrow when it is not, so a stalled photo never looks like one that is loading and the
#     box keeps its size either way. Photos only: on a video that slot carries the play button and
#     on a document the file icon, so both keep what they have.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java",
    [
        ("    protected void drawRadialProgress(Canvas canvas) {",
         "    private final RectF nelliMediaRect = new RectF();\n"
         "    private final Paint nelliMediaPaint = new Paint(Paint.ANTI_ALIAS_FLAG);\n"
         "    private final Path nelliMediaPath = new Path();\n"
         "    private void nelliDrawPhotoLoading(Canvas canvas) {\n"
         "        // NelliGram: an empty photo box says what it is doing. A ring while the file is\n"
         "        // coming down, a download arrow when it is not, so the two never look alike and\n"
         "        // neither reads as the broken cross this slot used to show.\n"
         "        final float cx = photoImage.getCenterX();\n"
         "        final float cy = photoImage.getCenterY();\n"
         "        final float r = dp(13);\n"
         "        nelliMediaPaint.setColor(getThemedColor(Theme.key_chat_mediaProgress));\n"
         "        nelliMediaPaint.setAlpha((int) (255 * radialProgressAlpha));\n"
         "        boolean nelliLoading = false;\n"
         "        final String nelliName = getFilename();\n"
         "        if (nelliName != null) {\n"
         "            nelliLoading = FileLoader.getInstance(currentAccount).isLoadingFile(nelliName);\n"
         "        }\n"
         "        if (nelliLoading) {\n"
         "            nelliMediaPaint.setStyle(Paint.Style.STROKE);\n"
         "            nelliMediaPaint.setStrokeWidth(dp(2.5f));\n"
         "            nelliMediaPaint.setStrokeCap(Paint.Cap.ROUND);\n"
         "            nelliMediaRect.set(cx - r, cy - r, cx + r, cy + r);\n"
         "            canvas.drawArc(nelliMediaRect, -90f, 270f, false, nelliMediaPaint);\n"
         "        } else {\n"
         "            nelliMediaPaint.setStyle(Paint.Style.FILL);\n"
         "            canvas.drawRect(cx - dp(1.5f), cy - dp(8), cx + dp(1.5f), cy + dp(2), nelliMediaPaint);\n"
         "            nelliMediaPath.rewind();\n"
         "            nelliMediaPath.moveTo(cx - dp(6), cy + dp(1));\n"
         "            nelliMediaPath.lineTo(cx + dp(6), cy + dp(1));\n"
         "            nelliMediaPath.lineTo(cx, cy + dp(8));\n"
         "            nelliMediaPath.close();\n"
         "            canvas.drawPath(nelliMediaPath, nelliMediaPaint);\n"
         "        }\n"
         "    }\n"
         "\n"
         "    protected void drawRadialProgress(Canvas canvas) {"),
        ("        radialProgress.draw(canvas);\n"
         "\n"
         "        if (withPeriod) {",
         "        if (!withPeriod && drawPhotoImage && currentMessageObject != null\n"
         "                && currentMessageObject.type == MessageObject.TYPE_PHOTO\n"
         "                && !photoImage.hasBitmapImage() && !currentMessageObject.needDrawBluredPreview()) {\n"
         "            nelliDrawPhotoLoading(canvas);\n"
         "        } else {\n"
         "            radialProgress.draw(canvas);\n"
         "        }\n"
         "\n"
         "        if (withPeriod) {"),
    ],
)
changes.append("chat: an empty photo box shows a loading ring or a download arrow, not a bare cross")


# 107. the pinned-message bar sits on the blurred green chat header, so the brand green it draws
#     its title in came out as green on green - the label was there but had nothing to stand
#     against. Pick the two lines' colours from the theme instead: pale greens in the dark theme,
#     deep greens on the light one, both well clear of the bar behind them.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java",
    [
        ("            ThemeBind.textColor(pinnedNameTextView[a], Theme.key_chat_topPanelTitle, getResourceProvider());",
         "            ThemeBind.textColor(pinnedNameTextView[a], Theme.key_chat_topPanelTitle, getResourceProvider());\n"
         "            // NelliGram: the bar is a green blur, so the brand green on it was green on green\n"
         "            pinnedNameTextView[a].setTextColor(Theme.isCurrentThemeDark() ? 0xffb6f7d4 : 0xff0a5c43);"),
        ("            ThemeBind.textColor(pinnedMessageTextView[a], Theme.key_chat_topPanelMessage, getResourceProvider());",
         "            ThemeBind.textColor(pinnedMessageTextView[a], Theme.key_chat_topPanelMessage, getResourceProvider());\n"
         "            pinnedMessageTextView[a].setTextColor(Theme.isCurrentThemeDark() ? 0xffe2fbee : 0xff1d4d3c);"),
    ],
)
changes.append("chat: pinned bar title and line in theme-aware greens, clear of the bar behind them")


# 108. while a photo is still coming down the cell draws a cancel cross in the middle of the box,
#     which on an empty or blurred photo reads as a picture that failed rather than one on its way -
#     he reported it twice from two different screens. Leave the ring to carry the progress and keep
#     the cross for videos, documents and every other media, where it is a button he uses.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/Cells/ChatMessageCell.java",
    [
        ("                    } else if (buttonState == 1) {\n"
         "                        return MediaActionDrawable.ICON_CANCEL;\n"
         "                    } else if (buttonState == 2) {\n"
         "                        return MediaActionDrawable.ICON_PLAY;",
         "                    } else if (buttonState == 1) {\n"
         "                        // NelliGram: a photo that is downloading shows its ring, not a cross\n"
         "                        return drawPhotoImage && currentMessageObject != null && currentMessageObject.type == MessageObject.TYPE_PHOTO ? MediaActionDrawable.ICON_NONE : MediaActionDrawable.ICON_CANCEL;\n"
         "                    } else if (buttonState == 2) {\n"
         "                        return MediaActionDrawable.ICON_PLAY;"),
    ],
)
changes.append("chat: a photo that is downloading shows its ring, not a cancel cross")


# 109. the list ended inside the footer: at rest the last row was cut through the middle by the tab
#     bar, and the two floating buttons sat over the time and badge of the rows below them. 103 took
#     the padding down to 24dp, which was less than the bar's own height. Clear both buttons, so the
#     last row always comes to rest above the sparkle and nothing has to be read through a button.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java",
    [
        ("                final int nelliBottom = Math.max(nelliList.getPaddingBottom(), AndroidUtilities.dp(24));",
         "                // NelliGram: the list comes to rest above the floating buttons, so the last\n"
         "                // row is never cut by the tab bar and no time or badge is read through one\n"
         "                final int nelliBottom = Math.max(nelliList.getPaddingBottom(), AndroidUtilities.dp(MAIN_TABS_HEIGHT + 74 + 40 + 8) + AndroidUtilities.navigationBarHeight);"),
    ],
)
changes.append("chats: list ends above the floating buttons, not under the tab bar")


# 110. the viewer drew the same cancel cross in the middle of a photo that was still coming down,
#     on top of a blurred preview, so the picture read as broken while it was loading. Show the
#     download glyph instead and let the arc that already runs around it carry the progress.
patch(
    "TMessagesProj/src/main/java/org/telegram/ui/PhotoViewer.java",
    [
        ("                    ContextCompat.getDrawable(parentActivity, R.drawable.cancel_big), // PROGRESS_CANCEL",
         "                    // NelliGram: a photo on its way shows the download glyph, not a cancel cross\n"
         "                    ContextCompat.getDrawable(parentActivity, R.drawable.load_big), // PROGRESS_CANCEL"),
    ],
)
changes.append("viewer: a downloading photo shows the download glyph, not a cancel cross")

for c in changes:
    print(c)
