from pathlib import Path


def require(path: str, snippets: tuple[str, ...]) -> str:
    source = Path(path).read_text(encoding="utf-8")
    for snippet in snippets:
        if snippet not in source:
            raise SystemExit(f"{path}: required Android compatibility code not found: {snippet}")
    return source


# Android defaults to Vulkan, while egui-wgpu retains its normal GL fallback
# when Vulkan cannot initialize. Do not force a single backend in this wrapper.
offscreen = require(
    "crates/rustudio-player/src/offscreen.rs",
    ("setup.instance_descriptor.backends = egui_wgpu::wgpu::Backends::VULKAN;",),
)
android_start = offscreen.find('#[cfg(target_os = "android")]')
windows_start = offscreen.find('#[cfg(target_os = "windows")]', android_start + 1)
if android_start < 0 or windows_start < 0:
    raise SystemExit("offscreen.rs: Android backend selection block changed; review before building")
if "backends = egui_wgpu::wgpu::Backends::GL" in offscreen[android_start:windows_start]:
    raise SystemExit("offscreen.rs: Android is being forced to GLES; refusing to bypass adaptive backend selection")

# The event loop remembers an interrupted startup/resume. A failed preferred
# backend is tried once on the other backend; a healthy fallback stays active
# until it too fails, then the preferred backend is retried.
native_loop = require(
    "src/native_loop.rs",
    (
        "fn begin_with_pref(path: std::path::PathBuf, pref: AndroidGraphicsPref) -> Self",
        'let fell_back = if preferred_gles {',
        'matches!(prev, "starting-gles" | "vulkan-ok")',
        'matches!(prev, "starting-vulkan" | "gles-ok")',
        "let gles = if fell_back { !preferred_gles } else { preferred_gles };",
        'let state = if gles { "starting-gles" } else { "starting-vulkan" };',
        "setup.instance_descriptor.backends = if startup.gles { Backends::GL } else { Backends::VULKAN };",
        "startup.resuming();",
        "startup.first_redraw();",
        "fn android_recovers_from_interrupted_graphics_startup()",
        "fn android_opengl_pref_falls_back_to_vulkan_and_recovers()",
        "let fallback_gl = launch(AndroidGraphicsPref::Vulkan);",
    ),
)

# Verify the latest upstream's device-specific Vulkan safety rules. Known
# legacy Adreno 3xx-5xx and Mali <= r20p0 Vulkan drivers are bypassed in favor
# of GLES; Turnip/Freedreno/Mesa adapters are not accidentally blocklisted.
gpu_caps = require(
    "crates/rustudio-render/src/gpu_caps.rs",
    (
        "pub fn android_vulkan_blocklist_reason(info: &wgpu::AdapterInfo)",
        "(300..600).contains(&n)",
        "rel.is_some_and(|r| r <= 20)",
        "name_l.contains(\"turnip\")",
        "fn android_skip_pipeline_cache(pointer_bits: u32, sampled_textures: u32)",
        "android_skip_pipeline_cache(usize::BITS, limits.max_sampled_textures_per_shader_stage)",
    ),
)

# The wrapper changes required GLES to optional so Vulkan-only-capable devices
# are not excluded by Android package filtering.
manifest = require(
    "tools/android/AndroidManifest.xml",
    ('<uses-feature android:glEsVersion="0x00030000" android:required="false" />',),
)

print("Verified: adaptive Vulkan/GLES retry, driver blocklist, 32-bit cache safeguards, and optional GLES manifest feature.")
