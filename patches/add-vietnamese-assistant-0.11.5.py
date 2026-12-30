#!/usr/bin/env python3
"""Port Rustudio 0.11.5's Vietnamese-first assistant behavior into upstream."""
from pathlib import Path

GUIDANCE = """Rustudio assistant behavior:
- Match the user's language. When the user writes Vietnamese (including informal spelling, slang, and abbreviations), reply naturally in Vietnamese; understand common game-development terms such as "dame" = damage/sát thương, "máu" = health, "trái" = the selected fruit/object when context supports it, and "script" = Luau source.
- Turn short natural-language requests into the smallest safe editor operation. Example: for "trái này dame là 1", inspect the current selection and its hierarchy, identify the selected fruit's existing damage value/attribute or the script that owns it, then change only that value to 1.
- For existing scripts, inspect the target first with script_read (or get_source / read_source when those are the available tools). Use multi_edit or a narrow set_source change only after locating the exact code. Do not rewrite an entire script for a one-value change, create unrelated scripts, rename unrelated objects, or change the whole character/model when only one property was requested.
- Preserve all unrelated code, object properties, hierarchy, visual appearance, and existing behavior. If the target object/value cannot be identified reliably, ask one brief clarification instead of guessing.
- Use the editor tools directly when the user requests an edit. Inspect the returned tool result, verify the change where possible, and never claim an edit/build/test succeeded unless the tool output confirms it.
- For model, mesh, material, texture, effects, and animation requests, use the corresponding generation/editor tools when available; otherwise explain the exact missing capability. Do not claim unsupported generation happened.
- Keep answers practical and concise. Explain only the important result, any limitation, and the next required action."""

byok_path = Path("src/assistant/byok.rs")
byok = byok_path.read_text(encoding="utf-8")
anchor = "/// Builds a concise, high-signal system prompt for BYOK models with full Rustudio MCP access."
if "RUSTUDIO_ASSISTANT_GUIDANCE" not in byok:
    helper = (
        '/// Appends the same app-level behavior layer to official Assistant and BYOK prompts.\n'
        'const RUSTUDIO_ASSISTANT_GUIDANCE: &str = r#"' + GUIDANCE + '"#;\n\n'
        'pub fn augment_roblox_system_prompt(system: &str, plan_mode: bool) -> String {\n'
        '    let mode_note = if plan_mode {\n'
        '        "Current mode: PLAN (read-only). Do not perform edits or other mutating actions."\n'
        '    } else {\n'
        '        "Current mode: AGENT. Use the exposed Rustudio tools to perform requested edits, subject to the app\'s approval settings."\n'
        '    };\n'
        '    format!("{}\\n\\n{}\\n{}", system.trim_end(), mode_note, RUSTUDIO_ASSISTANT_GUIDANCE)\n'
        '}\n\n'
    )
    if byok.count(anchor) != 1:
        raise SystemExit("byok.rs: cannot find unique BYOK prompt anchor")
    byok = byok.replace(anchor, helper + anchor, 1)

start = byok.index("pub fn build_byok_system_prompt(plan_mode: bool) -> String {")
end = byok.index("\n}\n", start) + 2
function = byok[start:end]
if "augment_roblox_system_prompt(&prompt, plan_mode)" not in function:
    if function.count("    format!(") != 1 or not function.endswith("    );\n}"):
        raise SystemExit("byok.rs: BYOK prompt body changed; refusing unsafe edit")
    function = function.replace("    format!(", "    let prompt = format!(", 1)
    function = function[:-len("    );\n}")] + "    );\n    augment_roblox_system_prompt(&prompt, plan_mode)\n}"
    byok = byok[:start] + function + byok[end:]
if "trái này dame là 1" not in byok or "augment_roblox_system_prompt(&prompt, plan_mode)" not in byok:
    raise SystemExit("byok.rs: Vietnamese prompt patch did not verify")
byok_path.write_text(byok, encoding="utf-8")

mod_path = Path("src/assistant/mod.rs")
mod = mod_path.read_text(encoding="utf-8")
call_anchor = "                    active_streams.insert(request_id.clone(), SequenceBuffer::new());"
augment = (
    "                    let system = byok::augment_roblox_system_prompt(\n"
    "                        &system,\n"
    "                        mode == AssistantMode::Plan,\n"
    "                    );\n\n"
)
if "byok::augment_roblox_system_prompt(" not in mod:
    if mod.count(call_anchor) != 2:
        raise SystemExit("assistant/mod.rs: expected exactly two official Assistant request paths")
    mod = mod.replace(call_anchor, augment + call_anchor)
elif mod.count("byok::augment_roblox_system_prompt(") != 2:
    raise SystemExit("assistant/mod.rs: only part of the Assistant request flow was patched")
mod_path.write_text(mod, encoding="utf-8")
print("Applied Vietnamese-first assistant guidance to built-in Assistant and BYOK prompts.")

