from pathlib import Path

path = Path("crates/rustudio-player/src/game_view.rs")
source = path.read_text(encoding="utf-8")

# 0.11.2 tightened this check for desktop docked panels. On Android, however,
# egui can report the native game surface as a sibling Background layer. If
# TouchPhase::Start is discarded here, the finger is never registered and the
# movement stick, jump button and camera drag all stop receiving that finger.
old = """            let is_game_layer = |pos: Pos2| -> bool {
                touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
            };
"""
new = """            let is_game_layer = |pos: Pos2| -> bool {
                let layer = ctx.layer_id_at(pos);
                if cfg!(target_os = "android") {
                    android_touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                } else {
                    touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                }
            };
"""
if source.count(old) != 1:
    raise SystemExit("game_view.rs: expected the 0.11.2 viewport touch-layer check exactly once")

helper_anchor = "/// Collapse multiple `TouchPhase::Move` samples"
helper = """/// Android native touch can be reported on a sibling Background layer even
/// when the finger is physically inside the Play viewport. Accept that case,
/// but continue rejecting modal dialogs, touches outside the viewport, and
/// foreground windows. Desktop retains the stricter layer check above.
pub(crate) fn android_touch_targets_game_viewport(
    rect: Rect,
    vp_layer: egui::LayerId,
    modal_open: bool,
    top_layer_at_pos: Option<egui::LayerId>,
    pos: Pos2,
) -> bool {
    if modal_open || !rect.contains(pos) {
        return false;
    }
    match top_layer_at_pos {
        None => true,
        Some(layer) => layer == vp_layer || layer.order == egui::Order::Background,
    }
}

#[cfg(test)]
mod android_touch_layer_tests {
    use super::*;

    #[test]
    fn android_native_touch_accepts_background_surface_but_blocks_overlays() {
        let rect = Rect::from_min_max(egui::pos2(0.0, 0.0), egui::pos2(800.0, 450.0));
        let viewport = egui::LayerId::new(egui::Order::Background, egui::Id::new("viewport"));
        let sibling_background = egui::LayerId::new(egui::Order::Background, egui::Id::new("native_surface"));
        let foreground = egui::LayerId::new(egui::Order::Middle, egui::Id::new("dialog"));
        let inside = egui::pos2(400.0, 225.0);
        let outside = egui::pos2(820.0, 225.0);

        assert!(android_touch_targets_game_viewport(rect, viewport, false, Some(viewport), inside));
        assert!(android_touch_targets_game_viewport(rect, viewport, false, Some(sibling_background), inside));
        assert!(android_touch_targets_game_viewport(rect, viewport, false, None, inside));
        assert!(!android_touch_targets_game_viewport(rect, viewport, false, Some(foreground), inside));
        assert!(!android_touch_targets_game_viewport(rect, viewport, false, Some(sibling_background), outside));
        assert!(!android_touch_targets_game_viewport(rect, viewport, true, Some(viewport), inside));
    }
}

"""
if source.count(helper_anchor) != 1:
    raise SystemExit("game_view.rs: touch helper insertion point changed; refusing unsafe patch")
if "pub(crate) fn android_touch_targets_game_viewport(" not in source:
    source = source.replace(helper_anchor, helper + helper_anchor, 1)

source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("Patched Android native touch layer routing and added regression coverage.")
