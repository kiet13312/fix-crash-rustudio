from pathlib import Path

path = Path("crates/rustudio-player/src/offscreen.rs")
source = path.read_text(encoding="utf-8")

old = """            #[cfg(target_os = "android")]
            if egui_wgpu::wgpu::Backends::from_env().is_none() {
                // Start with a Vulkan-only instance on Android so `create_surface`
                // never registers both Vulkan (`vkCreateAndroidSurfaceKHR`) and
                // EGL (`ANativeWindow_setBuffersGeometry`) on the same
                // `ANativeWindow` (which makes `eglCreateWindowSurface` fail with
                // `BadAlloc`/`BadSurface` if GLES is chosen). `egui_wgpu::winit`
                // cleanly drops the Vulkan surface and falls back to a GL-only
                // instance if Vulkan cannot initialize on a device.
                setup.instance_descriptor.backends = egui_wgpu::wgpu::Backends::VULKAN;
            }"""

new = """            #[cfg(target_os = "android")]
            if egui_wgpu::wgpu::Backends::from_env().is_none() {
                // Android startup compatibility: use the GLES backend directly.
                // Avoid Vulkan loader/driver initialization during app launch;
                // this keeps startup consistent across 32-bit and 64-bit builds.
                // GLES 3 is declared as an Android feature in the manifest.
                setup.instance_descriptor.backends = egui_wgpu::wgpu::Backends::GL;
            }"""

if source.count(old) == 1:
    source = source.replace(old, new, 1)
elif source.count(new) == 1:
    print("Android GLES-only startup backend patch already present.")
else:
    raise SystemExit("Expected Android Vulkan backend block was not found exactly once; refusing unsafe patch.")

path.write_text(source, encoding="utf-8")
print("Applied Android GLES-only backend startup patch.")
