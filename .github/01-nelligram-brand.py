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

for c in changes:
    print(c)
