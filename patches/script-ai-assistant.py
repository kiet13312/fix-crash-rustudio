#!/usr/bin/env python3
"""Improve Rustudio Assistant prompts and add the OmniRoute provider preset."""
from pathlib import Path

path = Path("src/assistant/mod.rs")
source = path.read_text(encoding="utf-8")

marker = 'const AUTO_RETRY_MAX_PARTIAL_TEXT: usize = 800;\n'
helper = r'''
/// Adds Vietnamese-first communication and minimal, context-aware Luau editing guidance.
fn augment_system_prompt(system: String) -> String {
    const GUIDANCE: &str = r#"
LANGUAGE AND COMMUNICATION:
- Detect and respond in the user's language. Vietnamese is fully supported.
- Understand informal Vietnamese, omitted accents, abbreviations, and colloquial game-development requests.
- If the user writes Vietnamese, answer in clear, natural Vietnamese unless they explicitly request another language.
- Keep explanations short and preserve Roblox/Luau API names exactly.

MINIMAL NATURAL-LANGUAGE SCRIPT EDITING:
- Treat short requests as small changes to the existing project, not requests to design a large new system.
- Resolve phrases such as "trái này" to the currently selected object only after checking the current Studio selection and hierarchy.
- Understand common shorthand: "dame" means damage/sát thương; "máu" means health. Match these ideas to the actual variables, properties, attributes, and naming already used by the project.
- Example: for "trái này dame là 1", inspect the selected fruit and its existing behavior script, find the real damage value, then change only that value to 1. Use script_read before multi_edit; use set_properties or attributes when the value belongs on an instance rather than in a script.
- Preserve the existing script, object names, hierarchy, and behavior. Make the smallest safe edit; do not rewrite a whole file, create extra scripts, or add unrelated systems.
- If the target object or damage field cannot be identified from the selection and project context, ask one short clarification instead of inventing a field or changing the wrong object.
- Actually apply the requested edit with available tools when the user asks for a change; do not merely explain how. Never claim success unless the tool confirms it.

ROBLOX LUAU ENGINEERING:
- Treat scripts as Roblox Luau, not generic Lua. Prefer task.wait, task.spawn, and current Roblox APIs.
- Inspect the selected instance, existing script, related objects, and available tools before making changes.
- Use multi_edit for surgical script edits and set_properties for instance property changes. Use the correct Script, LocalScript, or ModuleScript context.
- Check nil references, server/client execution context, event connection leaks, and common runtime errors.
- Prefer robust, readable, efficient code over unnecessary complexity. Avoid inventing APIs or properties.

CONTENT CREATION AND VISUAL WORKFLOWS:
- For 3D object requests, use the available generate_procedural_model or generate_mesh tool when supported; do not merely describe a model if the tool can create it in the current document.
- For material and texture requests, use generate_material or generate_texture when the target and backend support them.
- For visual effects such as fire, smoke, sparks, explosions, beams, trails, and particles, create Roblox-native Luau using ParticleEmitter, Attachment, Beam, Trail, PointLight, TweenService, and Debris as appropriate. Use valid properties and clean up temporary instances.
- For animation requests, use the existing Animation Editor and its editable keyframe workflow where available. If no animation-editing tool is exposed in the current session, generate a usable Luau animation controller or keyframe setup and clearly state that it is script-based, not an imported AI-generated animation.
- Do not claim Hunyuan3D, Wan, image generation, or video generation was run unless a connected generation backend actually returned an asset.
- Prefer editable Roblox instances, meshes, materials, textures, and keyframes over a video-only result.
"#;
    if system.trim().is_empty() {
        GUIDANCE.to_string()
    } else {
        format!("{system}\n\n{GUIDANCE}")
    }
}

#[cfg(test)]
mod vietnamese_prompt_tests {
    use super::augment_system_prompt;

    #[test]
    fn adds_vietnamese_and_luau_guidance_to_existing_prompt() {
        let result = augment_system_prompt("base prompt".to_string());
        assert!(result.starts_with("base prompt"));
        assert!(result.contains("Vietnamese is fully supported"));
        assert!(result.contains("Roblox Luau"));
    }

    #[test]
    fn supplies_guidance_when_upstream_prompt_is_empty() {
        let result = augment_system_prompt(String::new());
        assert!(result.contains("LANGUAGE AND COMMUNICATION"));
        assert!(result.contains("Roblox Luau"));
    }

    #[test]
    fn teaches_small_vietnamese_damage_edits_without_rewriting_scripts() {
        let result = augment_system_prompt(String::new());
        assert!(result.contains("trái này dame là 1"));
        assert!(result.contains("change only that value to 1"));
        assert!(result.contains("do not rewrite a whole file"));
    }
}
'''
if source.count(marker) != 1:
    raise SystemExit("assistant/mod.rs: could not locate unique constants anchor")
if "fn augment_system_prompt(system: String)" not in source:
    source = source.replace(marker, marker + helper, 1)

field = 'conversation: ConversationPayload {\n                            system,'
if source.count(field) == 2:
    source = source.replace(field, 'conversation: ConversationPayload {\n                            system: augment_system_prompt(system),')
elif source.count('system: augment_system_prompt(system),') != 2:
    raise SystemExit("assistant/mod.rs: expected both native and web prompt sites")

byok_line = 'let system = byok::build_byok_system_prompt(mode == AssistantMode::Plan);'
byok_augmented = 'let system = augment_system_prompt(byok::build_byok_system_prompt(mode == AssistantMode::Plan));'
if source.count(byok_line) == 1:
    source = source.replace(byok_line, byok_augmented, 1)
elif source.count(byok_augmented) != 1:
    raise SystemExit("assistant/mod.rs: could not locate BYOK system prompt call")
path.write_text(source, encoding="utf-8")
print("Applied the same Vietnamese/minimal-edit guidance to built-in Assistant and BYOK/OmniRoute requests.")

# Register OmniRoute as an OpenAI-compatible local gateway preset.
byok_path = Path("src/assistant/byok.rs")
byok = byok_path.read_text(encoding="utf-8")
empty_custom = "            custom_providers: Vec::new(),"
omni_custom = """            custom_providers: vec![CustomOpenAiProvider {
                id: "omniroute-local".into(),
                name: "OmniRoute (Free model gateway)".into(),
                base_url: "http://127.0.0.1:20128/v1".into(),
                api_key: String::new(),
                model: "auto".into(),
                api_mode: OpenAiApiMode::ChatCompletions,
            }],"""
if byok.count(empty_custom) == 1:
    byok = byok.replace(empty_custom, omni_custom, 1)
elif byok.count('id: "omniroute-local".into()') == 0:
    raise SystemExit("byok.rs: expected default custom_providers field; refusing unsafe edit")

# Existing installations deserialize a saved config instead of using Default.
# Migrate those configs too, without replacing user-created providers or settings.
load_marker = "    pub fn load() -> Self {\n"
ensure_method = """    fn ensure_omniroute_provider(&mut self) {
        if !self.custom_providers.iter().any(|p| p.id == "omniroute-local") {
            self.custom_providers.insert(0, CustomOpenAiProvider {
                id: "omniroute-local".into(),
                name: "OmniRoute (Free model gateway)".into(),
                base_url: "http://127.0.0.1:20128/v1".into(),
                api_key: String::new(),
                model: "auto".into(),
                api_mode: OpenAiApiMode::ChatCompletions,
            });
        }
    }

"""
if byok.count(load_marker) == 1 and "fn ensure_omniroute_provider(&mut self)" not in byok:
    byok = byok.replace(load_marker, ensure_method + load_marker, 1)
elif "fn ensure_omniroute_provider(&mut self)" not in byok:
    raise SystemExit("byok.rs: could not locate unique load() method")

load_parse = "            serde_json::from_str(&raw).unwrap_or_default()"
load_parse_migrated = """            let mut config: Self = serde_json::from_str(&raw).unwrap_or_default();
            config.ensure_omniroute_provider();
            config"""
if byok.count(load_parse) == 2:
    byok = byok.replace(load_parse, load_parse_migrated)
elif byok.count("config.ensure_omniroute_provider();") != 2:
    raise SystemExit("byok.rs: expected native and web saved-config load paths")

if "omniroute-local" not in byok or "http://127.0.0.1:20128/v1" not in byok or 'model: "auto"' not in byok:
    raise SystemExit("OmniRoute preset verification failed")
if "openrouter-free" in byok or "openrouter/free" in byok or "gpt-6.3-astra" in byok:
    raise SystemExit("Paid Astra/OpenRouter preset must not remain")
byok_path.write_text(byok, encoding="utf-8")
print("Added OmniRoute preset to fresh configs and migrated saved configs without overwriting existing provider entries.")

# Make the script-edit tool itself encourage one-line/surgical changes.
tools_path = Path("src/assistant/tools.rs")
tools_source = tools_path.read_text(encoding="utf-8")
old_description = """description: "Edit a script's source code via ordered exact string replacements (or create a new Script/LocalScript/ModuleScript if it does not exist yet when className is provided). Always prefer multi_edit over execute_luau for editing scripts.".into(),"""
new_description = """description: "Edit a script's source code via ordered exact string replacements (or create a new Script/LocalScript/ModuleScript if it does not exist yet when className is provided). Always prefer multi_edit over execute_luau for editing scripts. For simple requests, read the existing script first and change only the required line/value; preserve unrelated code and do not create extra scripts unless requested.".into(),"""
if tools_source.count(old_description) == 1:
    tools_source = tools_source.replace(old_description, new_description, 1)
elif tools_source.count(new_description) != 1:
    raise SystemExit("tools.rs: could not locate unique multi_edit description")
tools_path.write_text(tools_source, encoding="utf-8")
print("Updated multi_edit tool description to favor minimal script edits.")
