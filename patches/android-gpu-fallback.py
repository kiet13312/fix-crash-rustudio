from pathlib import Path


def require(path: str, snippets: tuple[str, ...]) -> str:
    source = Path(path).read_text(encoding="utf-8")
    for snippet in snippets:
        if snippet not in source:
            raise SystemExit(f"{path}: required Android compatibility code not found: {snippet}")
    return source


# The upstream default uses Vulkan for Android Automatic. The reported device's
# viewport is visibly corrupted while Vulkan continues rendering, so a crash-only
# retry is not enough. Prefer GLES for Automatic and keep Vulkan as the retry.
native_loop_path = Path("src/native_loop.rs")
native_loop_source = native_loop_path.read_text(encoding="utf-8")
old_mapping = """            crate::studio_settings::GRAPHICS_MODE_OPENGL => Self::OpenGl,
            crate::studio_settings::GRAPHICS_MODE_VULKAN => Self::Vulkan,
            _ => Self::Automatic,"""
new_mapping = """            crate::studio_settings::GRAPHICS_MODE_OPENGL => Self::OpenGl,
            // Use GLES for Android Automatic: some mobile Vulkan drivers can
            // render the viewport incorrectly without crashing the process.
            crate::studio_settings::GRAPHICS_MODE_AUTOMATIC => Self::OpenGl,
            crate::studio_settings::GRAPHICS_MODE_VULKAN => Self::Vulkan,
            _ => Self::Automatic,"""
if native_loop_source.count(old_mapping) != 1:
    raise SystemExit("native_loop.rs: expected one Android graphics-mode mapping; refusing an unsafe edit")
native_loop_source = native_loop_source.replace(old_mapping, new_mapping, 1)
old_test = "assert_eq!(AndroidGraphicsPref::from_graphics_mode(GRAPHICS_MODE_AUTOMATIC), AndroidGraphicsPref::Automatic);"
new_test = "assert_eq!(AndroidGraphicsPref::from_graphics_mode(GRAPHICS_MODE_AUTOMATIC), AndroidGraphicsPref::OpenGl);"
if native_loop_source.count(old_test) != 1:
    raise SystemExit("native_loop.rs: expected one Automatic graphics-mode test; refusing an unsafe edit")
native_loop_source = native_loop_source.replace(old_test, new_test, 1)
native_loop_path.write_text(native_loop_source, encoding="utf-8")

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
        "crate::studio_settings::GRAPHICS_MODE_AUTOMATIC => Self::OpenGl,",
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

print("Applied GLES-first Android Automatic mode; verified Vulkan retry, driver checks, 32-bit safeguards, and optional GLES manifest feature.")
