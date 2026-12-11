from pathlib import Path

path = Path("tools/android/java/io/github/rippelz/rustudio/RustudioActivity.java")
source = path.read_text(encoding="utf-8")

start = source.find("protected void onCreate(Bundle savedInstanceState)")
if start < 0:
    raise SystemExit("RustudioActivity.onCreate not found; refusing to patch unknown lifecycle code.")

end = source.find("\n    }", start)
if end < 0:
    raise SystemExit("Could not locate end of RustudioActivity.onCreate.")

block = source[start:end]
extract_at = block.find("extractBundledResources();")
super_at = block.find("super.onCreate(savedInstanceState);")
if extract_at < 0 or super_at < 0 or extract_at > super_at:
    raise SystemExit("Unsafe NativeActivity startup order: resources must be staged before super.onCreate().")

print("Verified: bundled resources are extracted before NativeActivity starts the Rust thread; preserving upstream lifecycle order.")
