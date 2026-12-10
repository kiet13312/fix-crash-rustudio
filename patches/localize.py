from pathlib import Path

def replace_once(path, old, new):
    p = Path(path)
    s = p.read_text()
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{path}: expected exactly one match, got {n}")
    p.write_text(s.replace(old, new, 1))

locale = r'''//! Small compile-time UI translation layer for Android flavor builds.
pub fn tr(source: &'static str) -> &'static str {
    if option_env!("RUSTUDIO_LOCALE") != Some("vi") { return source; }
    match source {
        "Explorer" => "Khám phá",
        "Properties" => "Thuộc tính",
        "Props" => "Thuộc tính",
        "Output" => "Đầu ra",
        "Output & Command Bar" => "Đầu ra & Thanh lệnh",
        "Toolbox" => "Kho công cụ",
        "Terrain" => "Địa hình",
        "Terrain Editor" => "Chỉnh sửa địa hình",
        "Scripts" => "Mã lệnh",
        "Script Editor" => "Trình chỉnh sửa mã",
        "Anim" => "Hoạt ảnh",
        "Animation Editor" => "Trình chỉnh sửa hoạt ảnh",
        "Plugins" => "Tiện ích",
        "Assets" => "Tài nguyên",
        "Asset Manager" => "Quản lý tài nguyên",
        "AI Assistant" => "Trợ lý AI",
        "Rig Builder" => "Tạo bộ khung",
        "MicroProfiler" => "Phân tích hiệu năng",
        "Controller Emulator" => "Giả lập tay điều khiển",
        "Viewport" => "Khung nhìn",
        "Drafts" => "Bản nháp",
        "Bytecode" => "Mã byte",
        "Avatar Settings" => "Cài đặt nhân vật",
        "File Sync" => "Đồng bộ tệp",
        "Play Client" => "Chạy thử",
        "Plugin" => "Tiện ích",
        "None" => "Không",
        "Transform" => "Biến đổi",
        "Select" => "Chọn",
        "Move" => "Di chuyển",
        "Scale" => "Tỷ lệ",
        "Rotate" => "Xoay",
        "Lock" => "Khóa",
        "AI" => "AI",
        "Perf" => "Hiệu năng",
        "Pad" => "Điều khiển",
        _ => source,
    }
}
'''
Path("src/locale.rs").write_text(locale)
replace_once("src/lib.rs", "pub mod mobile_ui;\n", "pub mod mobile_ui;\npub mod locale;\n")

# Translate the mobile drawer names and main dock/tool labels.
p = Path("src/mobile_ui.rs"); s = p.read_text()
for source in ["Explorer","Props","Output","Toolbox","Terrain","Scripts","Anim","Plugins","Assets","AI","Rigs","Perf","Pad",
               "Properties","Output & Command Bar","Terrain Editor","Script Editor","Animation Editor","Asset Manager",
               "AI Assistant","Rig Builder","MicroProfiler","Controller Emulator"]:
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s)

p = Path("src/app.rs"); s = p.read_text()
for source in ["None","Transform","Select","Move","Scale","Rotate","Lock","Viewport","Explorer","Properties","Output",
               "Drafts","Bytecode","Avatar Settings","Terrain Editor","Toolbox","Asset Manager","File Sync",
               "AI Assistant","Controller Emulator","MicroProfiler","Script","Play Client","Plugin"]:
    # Only string literals used as match return values; targeted simple replacement.
    s = s.replace(f'=> "{source}",', f'=> crate::locale::tr("{source}"),')
p.write_text(s)

# Give the Vietnamese flavor a distinct app identity so both flavors can coexist.
manifest = Path("tools/android/AndroidManifest.xml")
m = manifest.read_text()
if 'package="io.github.rippelz.rustudio"' not in m:
    raise SystemExit("Android package declaration changed; review flavor identity patch")
if __import__("os").environ.get("RUSTUDIO_LOCALE") == "vi":
    m = m.replace('package="io.github.rippelz.rustudio"', 'package="io.github.rippelz.rustudio.vi"', 1)
    m = m.replace('android:label="Rustudio"', 'android:label="Rustudio Việt hóa"')
manifest.write_text(m)
print("Applied Rustudio locale flavor patch.")
