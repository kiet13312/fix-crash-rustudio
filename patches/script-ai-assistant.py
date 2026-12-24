#!/usr/bin/env python3
"""Improve Rustudio's built-in Assistant prompt for Vietnamese Luau workflows."""
from pathlib import Path

path = Path("src/assistant/mod.rs")
source = path.read_text(encoding="utf-8")

marker = 'const AUTO_RETRY_MAX_PARTIAL_TEXT: usize = 800;\n'
helper = r'''
/// Adds durable language and coding guidance to Roblox's fetched Assistant prompt.
/// This changes instructions only; it does not claim to embed or impersonate another model.
fn augment_system_prompt(system: String) -> String {
    const GUIDANCE: &str = r#"
LANGUAGE AND COMMUNICATION:
- Detect and respond in the user's language. Vietnamese is fully supported.
- Understand natural, informal Vietnamese, omitted accents, abbreviations, and colloquial game-development requests.
- If the user writes Vietnamese, answer in clear, natural Vietnamese unless they explicitly request another language.
- Do not force the user to translate technical requests into English. Preserve Roblox/Luau API names exactly.
- For short requests such as "trái này dame là 1", infer the likely intent only when the selected object and context make it unambiguous; otherwise ask one short question.

ROBLOX LUAU ENGINEERING:
- Treat scripts as Roblox Luau, not generic Lua. Prefer task.wait, task.spawn, and current Roblox APIs.
- Inspect the selected instance, existing script, related objects, and available tools before making changes.
- Make the smallest correct edit. Preserve unrelated code, object names, hierarchy, behavior, and existing style.
- When asked to change a property or mechanic, identify the correct object/property and implement the behavior in the appropriate Script, LocalScript, or ModuleScript.
- Explain briefly what changed and where. If code cannot safely be applied, return a complete usable script and state its intended location.
- Never claim code was changed, tested, or executed unless the corresponding tool operation actually succeeded.
- Check for nil references, server/client execution context, event connection leaks, and common runtime errors.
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
}
'''
if source.count(marker) != 1:
    raise SystemExit("assistant/mod.rs: could not locate unique constants anchor")
source = source.replace(marker, marker + helper, 1)

field = 'conversation: ConversationPayload {\n                            system,'
if source.count(field) != 2:
    raise SystemExit(f"assistant/mod.rs: expected 2 assistant request sites, found {source.count(field)}")
source = source.replace(field, 'conversation: ConversationPayload {\n                            system: augment_system_prompt(system),')
path.write_text(source, encoding="utf-8")
print("Added Vietnamese-first language and stronger Luau engineering guidance to both native and web Assistant requests.")

# Register OmniRoute as a local OpenAI-compatible gateway.
# OmniRoute is a self-hosted gateway; it is not a hosted API endpoint.
# The default loopback URL works only when OmniRoute is running on this same device.
# For a gateway running on another machine, users must edit the base URL to that
# machine's reachable LAN/server address. "auto" lets OmniRoute apply its routing combo.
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
elif byok.count(omni_custom) == 1:
    pass
else:
    raise SystemExit("byok.rs: expected default custom_providers field; refusing unsafe edit")
if "omniroute-local" not in byok or "http://127.0.0.1:20128/v1" not in byok or 'model: "auto"' not in byok:
    raise SystemExit("OmniRoute preset verification failed")
if "openrouter-free" in byok or "openrouter/free" in byok or "gpt-6.3-astra" in byok:
    raise SystemExit("Paid Astra/OpenRouter preset must not remain")
byok_path.write_text(byok, encoding="utf-8")
print("Added OmniRoute local gateway preset using model=auto; removed OpenRouter/Astra preset.");
