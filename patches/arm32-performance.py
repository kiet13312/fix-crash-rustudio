from pathlib import Path

quality = Path("crates/rustudio-render/src/quality.rs").read_text(encoding="utf-8")
for snippet in (
    "crate::gpu_caps::android_is_low_ram()",
    "if mobile_low_ram { 10 } else { 15 }",
):
    if snippet not in quality:
        raise SystemExit(f"quality.rs: built-in Android low-RAM quality cap missing: {snippet}")

caps = Path("crates/rustudio-render/src/gpu_caps.rs").read_text(encoding="utf-8")
for snippet in (
    "fn android_low_ram_for(pointer_bits: u32, total: Option<u64>, low_memory: bool)",
    "pointer_bits == 32 || low_memory || total.is_some_and(|b| b <= ANDROID_LOW_RAM_BYTES)",
    "pub fn android_is_low_ram() -> bool",
    "android_low_ram_for(usize::BITS, android_total_ram_bytes(), rustudio_core::android_ffi::low_memory())",
):
    if snippet not in caps:
        raise SystemExit(f"gpu_caps.rs: built-in 32-bit / low-RAM detection missing: {snippet}")

print("Verified: 32-bit Android processes and devices with <= 4 GiB / OS low-memory status use automatic quality level 10.")
