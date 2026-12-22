from pathlib import Path

path = Path("crates/rustudio-player/src/game_view.rs")
source = path.read_text(encoding="utf-8")

# 0.11.4 adds explicit dock-separator hit testing. Keep that guard while
# accepting Android's sibling Background layer as the native Play surface.
simple_old = """            let is_game_layer = |pos: Pos2| -> bool {
                touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
            };
"""
simple_new = """            let is_game_layer = |pos: Pos2| -> bool {
                let layer = ctx.layer_id_at(pos);
                if cfg!(target_os = "android") {
                    android_touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                } else {
                    touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                }
            };
"""

v114_first_old = """            let is_game_layer = |pos: Pos2| -> bool {
                !dock_separator_claims_point(ctx, pos)
                    && touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
            };
"""
v114_first_new = """            let is_game_layer = |pos: Pos2| -> bool {
                if dock_separator_claims_point(ctx, pos) {
                    false
                } else {
                    let layer = ctx.layer_id_at(pos);
                    if cfg!(target_os = "android") {
                        android_touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                    } else {
                        touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                    }
                }
            };
"""
v114_second_old = """                        let is_game_layer = |pos: Pos2| -> bool {
                            !dock_separator_claims_point(&ctx, pos)
                                && touch_targets_game_viewport(rect, vp_layer, modal_open, ctx.layer_id_at(pos), pos)
                        };
"""
v114_second_new = """                        let is_game_layer = |pos: Pos2| -> bool {
                            if dock_separator_claims_point(&ctx, pos) {
                                false
                            } else {
                                let layer = ctx.layer_id_at(pos);
                                if cfg!(target_os = "android") {
                                    android_touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                                } else {
                                    touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)
                                }
                            }
                        };
"""

if "android_touch_targets_game_viewport(" not in source:
    if source.count(v114_first_old) == 1 and source.count(v114_second_old) == 1:
        source = source.replace(v114_first_old, v114_first_new, 1)
        source = source.replace(v114_second_old, v114_second_new, 1)
    elif source.count(simple_old) == 1:
        source = source.replace(simple_old, simple_new, 1)
    else:
        raise SystemExit(
            "game_view.rs: expected the known 0.11.2 or 0.11.4 Play touch routing; "
            "refusing to patch a different input path"
        )
else:
    if source.count("android_touch_targets_game_viewport(rect, vp_layer, modal_open, layer, pos)") < 2:
        raise SystemExit("game_view.rs: Android touch helper exists but not all Play paths use it")

helper_anchor = "/// Collapse multiple " + chr(96) + "TouchPhase::Move" + chr(96) + " samples"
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
if "pub(crate) fn android_touch_targets_game_viewport(" not in source:
    if source.count(helper_anchor) != 1:
        raise SystemExit("game_view.rs: touch helper insertion point changed; refusing unsafe patch")
    source = source.replace(helper_anchor, helper + helper_anchor, 1)

if source.count("pub(crate) fn android_touch_targets_game_viewport(") != 1:
    raise SystemExit("game_view.rs: expected exactly one Android touch helper")
if source.count("mod android_touch_layer_tests") != 1:
    raise SystemExit("game_view.rs: expected exactly one Android touch regression test")
if "dock_separator_claims_point(ctx, pos)" not in source or "dock_separator_claims_point(&ctx, pos)" not in source:
    raise SystemExit("game_view.rs: 0.11.4 dock-separator guards were not preserved")

path.write_text(source, encoding="utf-8")
print("Patched both Android Play input paths; dock separators, modal dialogs, outside touches and foreground overlays remain blocked.")
