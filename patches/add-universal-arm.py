#!/usr/bin/env python3
from pathlib import Path

path = Path("tools/android/build-apk.sh")
source = path.read_text(encoding="utf-8")
needle = "        --universal)"
block = "\n".join([
    "        --universal-arm)",
    '            ABIS=("arm64-v8a" "armeabi-v7a")',
    '            OUT_SUFFIX="universal-arm"',
    "            ;;",
])
if source.count(needle) != 1:
    if '        --universal-arm)' in source:
        print("Universal ARM option already exists.")
    else:
        raise SystemExit("build-apk.sh: cannot find the unique --universal option")
else:
    source = source.replace(needle, block + "\n" + needle, 1)
    path.write_text(source, encoding="utf-8")
if 'ABIS=("arm64-v8a" "armeabi-v7a")' not in path.read_text(encoding="utf-8"):
    raise SystemExit("Universal ARM option did not verify")
print("Added one-APK packaging for arm64-v8a + armeabi-v7a.")
