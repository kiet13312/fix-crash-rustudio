from pathlib import Path

path = Path("tools/android/java/io/github/rippelz/rustudio/RustudioActivity.java")
source = path.read_text(encoding="utf-8")

old = """    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // NativeActivity and Activity must initialize their base Context/window
        // before this subclass touches files, assets, intents or native bridges.
        super.onCreate(savedInstanceState);

        // Keep startup failures visible in logcat, but do not let an optional
        // resource extraction or intent handler crash the whole editor.
        try {
            extractBundledResources();
        } catch (Throwable t) {
            Log.e(TAG, "Bundled resource extraction failed", t);
        }
        try {
            handleIncomingIntent(getIntent());
        } catch (Throwable t) {
            Log.e(TAG, "Incoming intent handling failed", t);
        }
        try {
            configureWindow();
        } catch (Throwable t) {
            Log.w(TAG, "configureWindow failed", t);
        }
        try {
            installImeBridgeView();
            installCaptureView();
            installWindowMetricsObserver();
        } catch (Throwable t) {
            Log.e(TAG, "Optional Android input bridge setup failed", t);
        }
    }"""

new = """    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // NativeActivity starts android_main from super.onCreate(). Extract the
        // bundled resources first so the Rust startup thread never races this copy.
        try {
            extractBundledResources();
        } catch (Throwable t) {
            Log.e(TAG, "Bundled resource extraction failed", t);
        }
        try {
            handleIncomingIntent(getIntent());
        } catch (Throwable t) {
            Log.e(TAG, "Incoming intent handling failed", t);
        }

        // This call starts the native activity/runtime; keep it after resource staging.
        super.onCreate(savedInstanceState);

        try {
            configureWindow();
        } catch (Throwable t) {
            Log.w(TAG, "configureWindow failed", t);
        }
        try {
            installImeBridgeView();
            installCaptureView();
            installWindowMetricsObserver();
        } catch (Throwable t) {
            Log.e(TAG, "Optional Android input bridge setup failed", t);
        }
    }"""

if source.count(old) == 1:
    source = source.replace(old, new, 1)
elif source.count(new) == 1:
    print("Correct NativeActivity resource-before-native startup order already applied.")
else:
    raise SystemExit("RustudioActivity.onCreate no longer matches expected startup patch; refusing unsafe patch.")

old_catch = """        } catch (IOException e) {
            Log.e(TAG, "Failed extracting bundled resources", e);
        }
    }

    private String getAppVersionStamp()"""
new_catch = """        } catch (Throwable e) {
            Log.e(TAG, "Failed extracting bundled resources", e);
        }
    }

    private String getAppVersionStamp()"""
if source.count(old_catch) == 1:
    source = source.replace(old_catch, new_catch, 1)
elif source.count(new_catch) == 1:
    print("Resource extraction failure guard already applied.")
else:
    raise SystemExit("Resource extraction catch block changed upstream; refusing unsafe patch.")

path.write_text(source, encoding="utf-8")
print("Applied NativeActivity startup ordering and extraction error logging patch.")
