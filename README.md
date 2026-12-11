# Rustudio Android — landscape language builds

This repository builds four Android APK variants from the official Rustudio source:

| Language | 64-bit ARM | 32-bit ARM |
|---|---|---|
| Vietnamese | `rustudio-vietnamese-arm64-v8a` artifact | `rustudio-vietnamese-armeabi-v7a` artifact |
| English | `rustudio-english-arm64-v8a` artifact | `rustudio-english-armeabi-v7a` artifact |

## What each build changes

- **Landscape-only Android activity:** the manifest and Java activity both reject portrait orientation requests, so the editor stays horizontal after launch and during activity callbacks.
- **Vietnamese flavor:** applies the Vietnamese UI patch and uses the separate package ID `io.github.rippelz.rustudio.vi`, so it can be installed alongside the English package.
- **English flavor:** skips the localization patch and keeps the upstream English interface and package ID `io.github.rippelz.rustudio`.
- **32-bit ARM flavor:** also applies the conservative automatic graphics-quality cap for older 32-bit ARM phones.

Both language flavors are built for both ARM ABIs in the same GitHub Actions matrix. A green build verifies compilation, package identity, architecture contents, and the landscape patch; it does not by itself prove that the app launches successfully on every Android device.

## Download

Open **Actions**, select **Rustudio Android (Landscape / Vietnamese + English)**, and open the latest successful run. Download the artifact matching your language and device architecture.

## GPU compatibility note

The workflow retains upstream's Vulkan-first Android initialization and its existing GL fallback. It does not force GLES globally, because forcing one backend can make startup worse on devices whose drivers behave better with the other backend. The workflow's compatibility patches are guarded so an upstream source change stops the build rather than silently applying an incomplete patch.
