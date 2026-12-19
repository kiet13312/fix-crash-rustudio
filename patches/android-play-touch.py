from pathlib import Path

path = Path("crates/rustudio-player/src/game_view.rs")
source = path.read_text(encoding="utf-8")

old = '''            let is_game_layer = |pos: Pos2| -> bool {
                !dock_separator_claims_point(ctx, pos)
                    && touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
            };
'''
new = '''            // Match the 0.11.1 Android touch hit-test: egui may report the
            // Background layer for a finger inside the native game surface.
            // The newer helper accepts only the viewport layer and therefore
            // drops TouchPhase::Start on that Background layer. A dropped Start
            // prevents PlayerModule from tracking the finger, breaking the
            // movement thumbstick, camera drag and jump button together.
            // Keep the newer dock-separator guard and modal/viewport bounds.
            let android_native_touch = cfg!(target_os = "android") && self.native_touch_mode();
            let is_game_layer = |pos: Pos2| -> bool {
                if dock_separator_claims_point(ctx, pos) || modal_open || !rect.contains(pos) {
                    return false;
                }
                if android_native_touch {
                    match ctx.layer_id_at(pos) {
                        None => true,
                        Some(layer) => layer == vp_layer || layer.order == egui::Order::Background,
                    }
                } else {
                    touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
                }
            };
'''
if source.count(old) != 1:
    raise SystemExit("game_view.rs: expected exactly one viewport touch hit-test block")
source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("Restored 0.11.1 Android viewport touch-layer acceptance while preserving newer modal and dock-separator guards.")
