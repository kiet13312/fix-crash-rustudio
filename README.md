# Rustudio Android GLES test build

This repository is a small build wrapper for testing an Android startup-crash workaround. It checks out the official source from https://github.com/rustudio-org/rustudio during the GitHub Actions run, changes the Android wgpu default backend from Vulkan to GLES, then builds ARM64 and ARM32 APKs.

The upstream source is not duplicated here. The source remains maintained by the Rustudio project; this repository only contains the build workflow and the experimental patch instructions.

## Get the APKs

Open **Actions**, select **Android GLES test APKs**, and open the latest successful run. Download the `rustudio-android-arm64-v8a` artifact for most modern Android phones, or `rustudio-android-armeabi-v7a` for 32-bit ARM devices.

## Important

The GLES change is an experimental diagnostic workaround, not a confirmed fix. A successful build does not prove the app will stop crashing on every device. The workflow applies the patch to the current upstream `main` branch, so it may need adjustment if upstream changes the relevant Rust file.
