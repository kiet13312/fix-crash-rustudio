from pathlib import Path

def require(path: str, snippet: str) -> str:
    source = Path(path).read_text(encoding="utf-8")
    if snippet not in source:
        raise SystemExit(f"{path}: required crash-recovery code not found: {snippet}")
    return source

offscreen = require(
    "crates/rustudio-player/src/offscreen.rs",
    "setup.instance_descriptor.backends = egui_wgpu::wgpu::Backends::VULKAN;",
)
android_block_start = offscreen.find('#[cfg(target_os = "android")]')
windows_block_start = offscreen.find('#[cfg(target_os = "windows")]', android_block_start + 1)
if android_block_start < 0 or windows_block_start < 0:
    raise SystemExit("offscreen.rs: Android backend selection block changed; review before building")
android_backend_block = offscreen[android_block_start:windows_block_start]
if "backends = egui_wgpu::wgpu::Backends::GL" in android_backend_block:
    raise SystemExit("offscreen.rs: Android is being forced to GLES; this bypasses adaptive recovery")

native_loop = require(
    "src/native_loop.rs",
    'let gles = matches!(previous.as_str(), "starting-vulkan" | "gles-ok");',
)
for snippet in (
    'let state = if gles { "starting-gles" } else { "starting-vulkan" };',
    "setup.instance_descriptor.backends = Backends::GL;",
    "startup.first_redraw();",
    "fn android_recovers_from_interrupted_graphics_startup()",
    "normal.resuming(); // Driver dies before the first frame after resume.",
    "assert!(recovered.gles);",
):
    if snippet not in native_loop:
        raise SystemExit(f"src/native_loop.rs: missing adaptive graphics recovery step: {snippet}")

manifest = require(
    "tools/android/AndroidManifest.xml",
    '<uses-feature android:glEsVersion="0x00030000" android:required="false" />',
)
print("Verified: Vulkan-first Android startup, persistent GLES fallback, retry logic, and optional GLES feature.")
