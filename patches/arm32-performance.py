from pathlib import Path

p = Path("crates/rustudio-render/src/quality.rs")
s = p.read_text()
old = '''        } else if cfg!(any(target_os = "ios", target_os = "android")) {
            10
        } else {
            MAX_LEVEL
        };'''
new = '''        } else if cfg!(target_os = "android") && cfg!(target_arch = "arm") {
            // 32-bit ARM phones are commonly memory- and GPU-constrained.
            // Keep automatic quality at or below level 5 to avoid expensive
            // high-detail effects and long draw distances on these devices.
            5
        } else if cfg!(any(target_os = "ios", target_os = "android")) {
            10
        } else {
            MAX_LEVEL
        };'''
if s.count(old) != 1:
    raise SystemExit(f"quality.rs: expected one Android quality cap, found {s.count(old)}")
p.write_text(s.replace(old, new, 1))
print("Applied conservative automatic graphics cap for 32-bit ARM Android.")
