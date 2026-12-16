# Rustudio Android — crash-aware landscape language builds

This repository builds four Android APK variants from the official Rustudio source ZIP supplied on 16 December 2026.

**Pinned upstream source:** [rustudio-org/rustudio commit 1326e44fde39cf1831b1efedb4c7c0f27acf7b9a](https://github.com/rustudio-org/rustudio/commit/1326e44fde39cf1831b1efedb4c7c0f27acf7b9a)

| Language | 64-bit ARM | 32-bit ARM |
|---|---|---|
| Vietnamese | `rustudio-vietnamese-arm64-v8a` artifact | `rustudio-vietnamese-armeabi-v7a` artifact |
| English | `rustudio-english-arm64-v8a` artifact | `rustudio-english-armeabi-v7a` artifact |

## Android graphics startup and crash recovery

The build does not force every phone to use one GPU backend. Rustudio uses its Android graphics preference and crash-recovery state:

- Android Automatic starts with OpenGL ES to avoid viewport corruption observed with Vulkan on some mobile GPU drivers.
- Android material texture arrays use the older CPU-generated mip chain instead of the newer render-to-texture GPU mip pass; other platforms retain the new GPU mip generator.
- Vulkan remains available as an explicit graphics preference and is the crash-recovery fallback if an OpenGL ES startup or resumed surface is interrupted before the first rendered frame.
- Once the fallback reaches its first frame, Rustudio keeps using it. If it later fails too, the preferred backend is retried.
- Rustudio's upstream Android GPU checks bypass known legacy Adreno 3xx–5xx and Mali r20p0-or-earlier Vulkan drivers in favor of GLES, while excluding Mesa/Turnip/Freedreno drivers from that blocklist.
- The workflow marks GLES 3 as optional in the Android manifest so a device that can use Vulkan is not rejected by package filtering solely because it does not advertise GLES 3.

Only Android Automatic is changed to GLES-first; explicit Vulkan selection remains available. The Android material mipmap upload restores the older CPU-generated levels while retaining the new rendering pipeline and shader code. The fallback state is still tracked per ABI and app version.

## Build variants

- **Landscape-only:** the Android manifest and activity both lock the editor to landscape.
- **Vietnamese:** applies the UI localization patch and uses package ID `io.github.rippelz.rustudio.vi`.
- **English:** retains the official English interface and package ID `io.github.rippelz.rustudio`.
- **32-bit ARM:** verifies upstream's built-in safeguards. A 32-bit process or an Android device with 4 GiB RAM or less / OS low-memory status receives automatic graphics quality level 10 instead of level 15. The Vulkan pipeline cache is also skipped on 32-bit Android processes.

## Build verification

The workflow pins the exact source commit, verifies the NativeActivity resource-staging order, checks the adaptive GPU recovery and driver safety code, applies landscape and language variants, then builds and inspects all four APKs.

A green CI build confirms compilation, package identity, ABI contents, and APK structure. It cannot guarantee that every proprietary device driver is free of runtime faults; the adaptive startup and driver checks are intended to recover from known startup failures.

## Download

Open **Actions**, select **Rustudio Android (Crash-aware GPU fallback / Landscape / Vietnamese + English)**, then open the latest successful run. Download the artifact matching the device architecture and language.
