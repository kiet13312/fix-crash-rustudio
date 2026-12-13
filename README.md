# Rustudio Android — crash-aware landscape language builds

This repository builds four Android APK variants from the official Rustudio source snapshot supplied on 13 December 2026.

**Pinned source:** [rustudio-org/rustudio commit 4bdf6d21be877aee411adc5fcb5c9e8f5bab42a5](https://github.com/rustudio-org/rustudio/commit/4bdf6d21be877aee411adc5fcb5c9e8f5bab42a5)

| Language | 64-bit ARM | 32-bit ARM |
|---|---|---|
| Vietnamese | `rustudio-vietnamese-arm64-v8a` artifact | `rustudio-vietnamese-armeabi-v7a` artifact |
| English | `rustudio-english-arm64-v8a` artifact | `rustudio-english-armeabi-v7a` artifact |

## Android graphics startup and crash recovery

The build deliberately does **not** force every phone to use OpenGL ES. GPU drivers differ, and a backend that works on one phone can crash on another.

- Rustudio starts with Vulkan on Android.
- It records whether the app reached its first rendered frame. When a Vulkan startup or a resumed surface is interrupted before that frame, the next launch switches to OpenGL ES.
- After GLES reaches a frame, Rustudio keeps using GLES. If that GLES startup is interrupted later, the next launch retries Vulkan.
- GLES 3 is marked optional in the manifest, so Vulkan-capable devices are not excluded just because Android does not advertise GLES 3 as a required feature.

This restores the recovery logic already present in the supplied upstream source. Forcing GLES in the build wrapper bypassed that logic and could make a device with a problematic GLES driver crash on every launch.

## What each build changes

- **Landscape-only Android activity:** the manifest and Java activity both reject portrait orientation requests, so the editor stays horizontal after launch and during activity callbacks.
- **Vietnamese flavor:** applies the Vietnamese UI patch and uses the separate package ID `io.github.rippelz.rustudio.vi`, so it can be installed alongside the English package.
- **English flavor:** skips the localization patch and keeps the upstream English package ID `io.github.rippelz.rustudio`.
- **32-bit ARM flavor:** applies the conservative automatic graphics-quality cap for older 32-bit ARM phones.

## Build verification

The workflow checks out the exact pinned source commit, verifies the NativeActivity resource-staging order and GPU recovery code, applies the Android compatibility and language patches, then builds and inspects all four APK variants.

A successful CI build confirms compilation, package identity, ABI contents, and APK structure. It cannot guarantee that every proprietary phone GPU driver is free of runtime bugs; the adaptive Vulkan/GLES startup is intended to recover from the interrupted-startup case handled by the upstream code.

## Download

Open **Actions**, select **Rustudio Android (Crash-aware GPU fallback / Landscape / Vietnamese + English)**, and open the latest successful run. Download the artifact matching the phone's CPU architecture and language.
