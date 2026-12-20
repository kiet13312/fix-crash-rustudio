from pathlib import Path

# Fix only the Play character's fallback colours. Do not alter rig selection,
# part construction, joints, movement, camera, or animation.
play_path = Path("crates/rustudio-player/src/play.rs")
play_source = play_path.read_text(encoding="utf-8")

old_fallback = """                if rig == RigType::R15 {
                    rig::BodyColors {
                        head: [163, 162, 165],
                        torso: [163, 162, 165],
                        left_arm: [163, 162, 165],
                        right_arm: [163, 162, 165],
                        left_leg: [163, 162, 165],
                        right_leg: [163, 162, 165],
                    }
                } else {
                    rig::BodyColors::default()
                }"""

new_fallback = """                // Use Studio's measured offline Play colours when the
                // signed-in avatar could not be loaded. The old R15-only
                // all-grey fallback made the existing character look as if
                // its skin had been replaced; keep the same rig and parts.
                rig::BodyColors::default(),"""

if play_source.count(old_fallback) != 1:
    raise SystemExit(
        "play.rs: expected exactly one all-grey R15 fallback; refusing to alter the character rig"
    )

play_source = play_source.replace(old_fallback, new_fallback, 1)

required_play = [
    "let (rig, _) = self.rig_choice();",
    "Some(a) => (",
    "a.colors,",
    "self.dress_character(m);",
    "fn character_look(&self)",
]
for needle in required_play:
    if needle not in play_source:
        raise SystemExit(f"play.rs: required avatar flow missing: {needle}")
if "[163, 162, 165]" in play_source:
    raise SystemExit("play.rs: all-grey fallback remains after patch")

# A Play avatar should dress the existing spawned rig, not replace its head,
# torso or limb meshes with a different body package. Keep colors, shirt,
# pants, T-shirt, face and accessories; leave the character's body geometry
# and skeleton untouched.
avatar_path = Path("crates/rustudio-engine/src/avatar.rs")
avatar_source = avatar_path.read_text(encoding="utf-8")

old_dress = """pub fn dress(doc: &mut doc::Document, model: Ref, look: &AvatarLook) {
    let no_face = put_on_body(doc, model, look);"""

new_dress = """pub fn dress(doc: &mut doc::Document, model: Ref, look: &AvatarLook) {
    // Preserve the rig's existing body meshes and skeleton. Apply appearance
    // details below (body colours are selected when the rig is constructed),
    // without replacing the character's head, torso or limb geometry.
    let no_face = false;"""

if avatar_source.count(old_dress) != 1:
    raise SystemExit(
        "avatar.rs: expected the Play dress entry point exactly once; refusing a broad avatar edit"
    )

avatar_source = avatar_source.replace(old_dress, new_dress, 1)

# Confirm the remaining skin/clothing details are still applied by this path.
for needle in [
    'add(doc, "Shirt", "ShirtTemplate", &look.shirt);',
    'add(doc, "Pants", "PantsTemplate", &look.pants);',
    'add(doc, "ShirtGraphic", "Graphic", &look.tshirt);',
    "let face = look.face.as_ref().filter(|_| !no_face);",
    "for (acc_idx, bytes) in look.accessories.iter().enumerate()",
]:
    if needle not in avatar_source:
        raise SystemExit(f"avatar.rs: expected skin/clothing application missing: {needle}")

if "let no_face = put_on_body(doc, model, look);" in avatar_source:
    raise SystemExit("avatar.rs: Play body-package replacement call remains")

play_path.write_text(play_source, encoding="utf-8")
avatar_path.write_text(avatar_source, encoding="utf-8")
print(
    "Fixed avatar skin only: preserved the existing rig/body meshes, restored offline fallback colours, "
    "and kept clothing, face and accessories. Movement, camera, joints and animations are untouched."
)
