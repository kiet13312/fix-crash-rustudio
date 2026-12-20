from pathlib import Path

path = Path("crates/rustudio-player/src/play.rs")
source = path.read_text(encoding="utf-8")

old = """                if rig == RigType::R15 {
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
                },"""

new = """                // Use Studio's measured offline Play colours when the
                // signed-in avatar could not be loaded. The old R15-only
                // all-grey fallback made the existing character look as if
                // its skin had been replaced; keep the same rig and parts.
                rig::BodyColors::default(),"""

if source.count(old) != 1:
    raise SystemExit(
        "play.rs: expected exactly one all-grey R15 fallback; refusing to alter the character rig"
    )

source = source.replace(old, new, 1)

# Guard against accidentally changing rig selection, appearance dressing,
# or character construction while fixing only the fallback colours.
required = [
    "let (rig, _) = self.rig_choice();",
    "Some(a) => (",
    "a.colors,",
    "self.dress_character(m);",
    "fn character_look(&self)",
]
for needle in required:
    if needle not in source:
        raise SystemExit(f"play.rs: required avatar flow missing: {needle}")

if "[163, 162, 165]" in source:
    raise SystemExit("play.rs: all-grey fallback remains after patch")

path.write_text(source, encoding="utf-8")
print("Fixed only the missing-avatar R15 skin-colour fallback; rig, parts, joints, clothing, animation and controls are unchanged.")
