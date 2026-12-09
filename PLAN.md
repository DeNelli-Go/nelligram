# NelliGram

An unofficial Telegram client for Android with a WhatsApp-style interface and extra customisation. Forked from [TelegramMessenger/Telegram-Android](https://github.com/TelegramMessenger/Telegram-Android), which is GPL-2.0.

Status: setup and planning. No build yet.

## Licence and Telegram's rules

- **GPL-2.0.** Anything built from this code and given to other people has to ship with its source. A "fork and use only, changes by permission" licence cannot apply to a fork of GPL code; the GPL decides the terms.
- **Telegram API Terms of Service** (core.telegram.org/api/terms):
  - use our own `api_id`, obtained from my.telegram.org;
  - the app title must not contain the word "Telegram" unless it comes after the word "Unofficial";
  - no official Telegram logo;
  - the app description has to say the app uses the Telegram API;
  - the basic Telegram features have to keep working;
  - no ghost mode, no tampering with read or typing statuses, no blocking self-destructing messages;
  - sponsored messages stay if channel content is shown.

## What upstream needs to build

From the upstream README: Android Studio 2025.1.4, Android NDK 27.2.12479018, Android SDK 36, submodules cloned, our own `release.keystore`, our own `google-services.json` (two Firebase Android apps) and values filled in `BuildVars.java`. Java plus native C++.

## Stages

**0. Identity and a first build**
- app name NelliGram, application id `com.denelli.nelligram`
- our own launcher icon
- our own `api_id`
- our own keystore and Firebase project
- debug APK built and installed on a phone

**1. WhatsApp look on the main screens**
- colours: dark teal header, green accent, cream chat wallpaper
- chat list: avatar on the left, name and last message, time on the right, green unread pill
- chat screen: green outgoing bubbles with a tail, white incoming, date chips
- input bar: emoji, attach, camera, mic
- bottom tabs and search

**2. Customisation**
- theme presets and custom accent colours
- per-chat wallpaper
- bubble colour and shape pickers
- font size and type
- chat list density
- icon packs

**3. Extra features that stay inside the API terms**
- message scheduling
- quick reply from the notification
- chat export
- app lock
- local-only extras that do not touch other clients

## Needs from Shamil

- an `api_id` from my.telegram.org (his Telegram account)
- a keystore password and a free Firebase project, or CI-only debug builds at first

The name, icon and colours are placeholders and can change at any time.
