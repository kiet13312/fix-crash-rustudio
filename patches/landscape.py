from pathlib import Path

# Rustudio's Android editor UI is designed for a wide workspace. Keep the
# activity in landscape at every launch and ignore later orientation requests
# from the device simulator or Android configuration callbacks.
manifest_path = Path("tools/android/AndroidManifest.xml")
manifest = manifest_path.read_text(encoding="utf-8")
old_manifest = 'android:screenOrientation="fullUser"'
new_manifest = 'android:screenOrientation="landscape"'
if manifest.count(old_manifest) == 1:
    manifest = manifest.replace(old_manifest, new_manifest, 1)
elif manifest.count(new_manifest) == 1:
    pass
else:
    raise SystemExit(
        "AndroidManifest.xml: expected one fullUser screenOrientation entry; "
        "upstream changed, so review the landscape patch."
    )
manifest_path.write_text(manifest, encoding="utf-8")

activity_path = Path("tools/android/java/io/github/rippelz/rustudio/RustudioActivity.java")
activity = activity_path.read_text(encoding="utf-8")
old_method = """    public void setOrientationMode(int mode) {
        runOnUiThread(() -> {
            int orientation;
            if (mode == 1) {
                orientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE;
            } else if (mode == 2) {
                orientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT;
            } else if (mode == 3) {
                orientation = ActivityInfo.SCREEN_ORIENTATION_LOCKED;
            } else {
                orientation = ActivityInfo.SCREEN_ORIENTATION_FULL_USER;
            }
            setRequestedOrientation(orientation);
        });
    }"""
new_method = """    public void setOrientationMode(int mode) {
        // This build is intentionally landscape-only. Ignore requests to rotate
        // the Android activity into portrait or follow the user's sensor.
        runOnUiThread(() ->
            setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        );
    }"""
if activity.count(old_method) == 1:
    activity = activity.replace(old_method, new_method, 1)
elif activity.count(new_method) == 1:
    pass
else:
    raise SystemExit(
        "RustudioActivity.java: setOrientationMode() no longer matches the "
        "known implementation; refusing an unsafe partial replacement."
    )
activity_path.write_text(activity, encoding="utf-8")

# Verify both layers were changed before allowing an APK build to continue.
assert 'android:screenOrientation="landscape"' in manifest_path.read_text(encoding="utf-8")
assert "ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE" in activity_path.read_text(encoding="utf-8")
print("Android orientation locked to landscape in the manifest and activity.")
