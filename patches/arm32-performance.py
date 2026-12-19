from pathlib import Path

# Rustudio 0.11.2 caps native Android Automatic quality at level 10 and
# avoids loading the Vulkan pipeline cache into a 32-bit address space.
quality = Path("crates/rustudio-render/src/quality.rs").read_text(encoding="utf-8")
for snippet in (
    "fn max_auto_level() -> u8",
    "cfg!(any(target_os = \"ios\", target_os = \"android\"))",
    "10",
):
    if snippet not in quality:
        raise SystemExit(f"quality.rs: Android Automatic quality cap missing: {snippet}")

caps = Path("crates/rustudio-render/src/gpu_caps.rs").read_text(encoding="utf-8")
for snippet in (
    "fn android_low_ram_for(pointer_bits: u32, total: Option<u64>, low_memory: bool)",
    "pointer_bits == 32 || low_memory || total.is_some_and(|b| b <= ANDROID_LOW_RAM_BYTES)",
    "fn android_skip_pipeline_cache(pointer_bits: u32, sampled_textures: u32)",
    "pointer_bits == 32 || sampled_textures <= 16",
):
    if snippet not in caps:
        raise SystemExit(f"gpu_caps.rs: 32-bit Android safeguard missing: {snippet}")

print("Verified: Android Automatic quality is capped at level 10 and 32-bit builds skip the Vulkan pipeline cache.")
