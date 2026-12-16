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

# Restore the pre-16 Dec CPU material-mipmap path on Android. The newer
# upstream renderer generates non-ACR material-array mipmaps with GPU render
# passes; older Rustudio uploaded CPU-generated levels. Keep the new renderer,
# shaders, material tables and GPU mip path on other platforms.
render_path = Path("crates/rustudio-render/src/render.rs")
render_source = render_path.read_text(encoding="utf-8")
helper_anchor = "impl MaterialArrays {\n"
cpu_helper = r"""
// Android compatibility: use the same CPU 2x2 mip chain as the earlier
// renderer instead of render-to-texture mip generation on mobile drivers.
fn android_cpu_material_mips(level0: &[u8], size: u32, channels: u32, squared: bool) -> Vec<u8> {
    let channels = channels as usize;
    let mut side = size as usize;
    if channels == 0 || side == 0 || level0.len() != side * side * channels {
        return Vec::new();
    }
    let mut previous = level0.to_vec();
    let mut out = previous.clone();
    while side > 1 {
        let half = (side / 2).max(1);
        let mut next = vec![0u8; half * half * channels];
        for y in 0..half {
            for x in 0..half {
                let x0 = (x * 2).min(side - 1);
                let x1 = (x0 + 1).min(side - 1);
                let y0 = (y * 2).min(side - 1);
                let y1 = (y0 + 1).min(side - 1);
                for c in 0..channels {
                    let at = |px: usize, py: usize| {
                        previous[(py * side + px) * channels + c] as f32 / 255.0
                    };
                    let v = [at(x0, y0), at(x1, y0), at(x0, y1), at(x1, y1)];
                    let avg = if squared && c < 3 {
                        (v.iter().map(|v| v * v).sum::<f32>() / 4.0).sqrt()
                    } else {
                        v.iter().sum::<f32>() / 4.0
                    };
                    next[(y * half + x) * channels + c] = (avg * 255.0 + 0.5) as u8;
                }
            }
        }
        out.extend_from_slice(&next);
        previous = next;
        side = half;
    }
    out
}

"""
if render_source.count(helper_anchor) != 1:
    raise SystemExit("render.rs: expected one MaterialArrays impl anchor; refusing an unsafe edit")
render_source = render_source.replace(helper_anchor, cpu_helper + helper_anchor, 1)

upload_anchor = """                let level0: std::borrow::Cow<'_, [u8]> = if self.size == crate::matpack::LAYER_SIZE {
                    std::borrow::Cow::Borrowed(data)
                } else {
                    std::borrow::Cow::Owned(downscale_material_level0(
                        crate::matpack::LAYER_SIZE,
                        self.size,
                        channels,
                        mode == egui_wgpu::mipgen::MipMode::Squared,
                        data,
                    ))
                };
                queue.write_texture(
"""
upload_replacement = """                let level0: std::borrow::Cow<'_, [u8]> = if self.size == crate::matpack::LAYER_SIZE {
                    std::borrow::Cow::Borrowed(data)
                } else {
                    std::borrow::Cow::Owned(downscale_material_level0(
                        crate::matpack::LAYER_SIZE,
                        self.size,
                        channels,
                        mode == egui_wgpu::mipgen::MipMode::Squared,
                        data,
                    ))
                };
                if cfg!(target_os = "android") {
                    let chain = android_cpu_material_mips(
                        &level0,
                        self.size,
                        channels,
                        mode == egui_wgpu::mipgen::MipMode::Squared,
                    );
                    if !chain.is_empty() {
                        let mut offset = 0usize;
                        let mut side = self.size;
                        for mip in 0..tex.mip_level_count() {
                            let bytes = (side as usize) * (side as usize) * channels as usize;
                            let Some(level) = chain.get(offset..offset + bytes) else {
                                break;
                            };
                            queue.write_texture(
                                wgpu::TexelCopyTextureInfo {
                                    texture: tex,
                                    mip_level: mip,
                                    origin: wgpu::Origin3d {
                                        x: 0,
                                        y: 0,
                                        z: layer,
                                    },
                                    aspect: wgpu::TextureAspect::All,
                                },
                                level,
                                wgpu::TexelCopyBufferLayout {
                                    offset: 0,
                                    bytes_per_row: Some(side * channels),
                                    rows_per_image: Some(side),
                                },
                                wgpu::Extent3d {
                                    width: side,
                                    height: side,
                                    depth_or_array_layers: 1,
                                },
                            );
                            offset += bytes;
                            side = (side / 2).max(1);
                        }
                        continue;
                    }
                }
                queue.write_texture(
"""
if render_source.count(upload_anchor) != 1:
    raise SystemExit("render.rs: expected one material mipmap upload block; refusing an unsafe edit")
render_source = render_source.replace(upload_anchor, upload_replacement, 1)
render_path.write_text(render_source, encoding="utf-8")

# Verify that Android uses the old CPU mip levels while other platforms keep
# the current GPU mip generator.
render_check = require(
    "crates/rustudio-render/src/render.rs",
    (
        "fn android_cpu_material_mips(level0: &[u8], size: u32, channels: u32, squared: bool) -> Vec<u8>",
        'if cfg!(target_os = "android") {',
        "android_cpu_material_mips(",
        "continue;",
        "pending_mips.push(egui_wgpu::mipgen::MipJob {",
    ),
)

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

print("Applied GLES-first Android Automatic mode and restored CPU material mipmaps on Android; verified Vulkan retry, driver checks, 32-bit safeguards, and optional GLES manifest feature.")
