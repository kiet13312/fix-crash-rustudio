from pathlib import Path

path = Path("crates/rustudio-player/src/game_view.rs")
source = path.read_text(encoding="utf-8")

old = '''            let is_game_layer = |pos: Pos2| -> bool {
                !dock_separator_claims_point(ctx, pos)
                    && touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
            };
'''
new = '''            // Android NativeActivity can report a top egui layer that does not
            // belong to the 3D viewport even when the finger is physically over
            // the game (for example the transparent native overlay / IME bridge).
            // Rejecting that layer here drops TouchPhase::Start before the
            // PlayerModule can receive either the movement stick or camera drag.
            // Keep viewport bounds, modal and dock-separator checks, and let
            // Gui::input_touches perform the per-control hit test below.
            let android_native_touch = cfg!(target_os = "android") && self.native_touch_mode();
            let is_game_layer = |pos: Pos2| -> bool {
                !dock_separator_claims_point(ctx, pos)
                    && if android_native_touch {
                        !modal_open && rect.contains(pos)
                    } else {
                        touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
                    }
            };
'''
if source.count(old) != 1:
    raise SystemExit("game_view.rs: expected exactly one viewport touch hit-test block")
source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("Android Play touch starts now reach the viewport hit-testing path without trusting the native overlay's top egui layer.")
