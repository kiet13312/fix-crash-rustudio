#!/usr/bin/env python3
"""Add compact GPT-6.3 Astra / Claude Fable 5.2 shortcuts to Script Editor."""
from pathlib import Path
import os

# 1) Add a small, collapsed prompt panel to each open script tab.
editor_path = Path("src/script_editor.rs")
editor = editor_path.read_text(encoding="utf-8")
marker = "        let full_name = self.full_name(r);\n"
if editor.count(marker) != 1:
    raise SystemExit("script_editor.rs: expected one full_name anchor; refusing ambiguous patch")

locale = os.environ.get("RUSTUDIO_LOCALE", "en").lower()
hint = "Ví dụ: Trái này dame là 1" if locale == "vi" else "Example: Set this fruit's damage to 1"
helper = (
    "Chọn AI để gửi yêu cầu cùng script đang mở."
    if locale == "vi"
    else "Choose an AI model to send a request with the open script."
)
empty_msg = "Nhập yêu cầu trước khi chọn AI." if locale == "vi" else "Enter a request before choosing an AI."
script_tail = "[Phần cuối script đã được lược bớt để giữ yêu cầu gọn.]" if locale == "vi" else "[The rest of the script was omitted to keep the request compact.]"

insert = f'''        // Compact AI entry point: reuse Rustudio's existing BYOK Assistant and its
        // secure API-key settings instead of embedding model weights or secrets.
        let ai_prompt_id = egui::Id::new(("script_ai_prompt", r));
        let mut ai_prompt = ui.ctx().data_mut(|data| {{
            data.get_temp::<String>(ai_prompt_id).unwrap_or_default()
        }});
        let mut selected_ai_provider: Option<crate::assistant::ProviderKey> = None;
        ui.collapsing(
            RichText::new("AI Script").strong().color(theme::select()),
            |ui| {{
                ui.label(RichText::new({helper!r}).small().color(theme::text_dim()));
                ui.add_sized(
                    egui::vec2(ui.available_width(), 58.0),
                    egui::TextEdit::multiline(&mut ai_prompt)
                        .desired_rows(2)
                        .hint_text({hint!r}),
                );
                ui.horizontal_wrapped(|ui| {{
                    if ui.button("GPT-6.3 Astra").clicked() {{
                        selected_ai_provider = Some(crate::assistant::ProviderKey::OpenAI);
                    }}
                    if ui.button("Claude Fable 5.2").clicked() {{
                        selected_ai_provider = Some(crate::assistant::ProviderKey::Anthropic);
                    }}
                }});
            }},
        );
        ui.ctx().data_mut(|data| data.insert_temp(ai_prompt_id, ai_prompt.clone()));

        if let Some(provider_key) = selected_ai_provider {{
            if ai_prompt.trim().is_empty() {{
                self.assistant.last_error = Some({empty_msg!r}.to_string());
            }} else {{
                let model = match &provider_key {{
                    crate::assistant::ProviderKey::OpenAI => "gpt-6.3-astra",
                    crate::assistant::ProviderKey::Anthropic => "claude-fable-5-2",
                    _ => unreachable!("AI Script only exposes the two supported model shortcuts"),
                }};
                self.assistant.byok.select_provider_key(Some(&provider_key), Some(model.to_string()));
                self.assistant.byok.reasoning_effort = crate::assistant::ReasoningEffort::High;
                if matches!(&provider_key, crate::assistant::ProviderKey::OpenAI) {{
                    // Astra's current API guide uses the Responses API.
                    self.assistant.byok.openai_api_mode = crate::assistant::OpenAiApiMode::Responses;
                }}

                let current_script = self.scripts.bufs.get(&r)
                    .map(|buf| buf.text.clone())
                    .unwrap_or_else(|| source.clone());
                let mut script_context: String = current_script.chars().take(24_000).collect();
                if current_script.chars().count() > 24_000 {{
                    script_context.push_str("\\n{script_tail}");
                }}
                let prompt = format!(
                    "You are a careful Roblox Luau coding assistant inside Rustudio.\\n\\
                     Work only on the currently open script named: {{}}.\\n\\
                     User request: {{}}\\n\\
                     Use the available script-editing tools to change only this script when that is supported.\\n\\
                     Preserve unrelated code and existing behavior. Do not edit other scripts, avatars, skins, or objects.\\n\\
                     If the request is ambiguous about which instance/object is meant, ask one short clarifying question instead of guessing.\\n\\
                     If you cannot edit the script directly, return a complete corrected Luau script and state where it belongs.\\n\\
                     Current script source follows:\\n----- SCRIPT START -----\\n{{}}\\n----- SCRIPT END -----",
                    full_name,
                    ai_prompt.trim(),
                    script_context
                );
                self.open_assistant_with_prompt(Some(prompt));
            }}
        }}
'''
# Convert Python repr-style single-quoted literals to valid Rust string literals.
# json.dumps yields double-quoted Rust-compatible escaped strings.
import json
for value in (helper, hint, empty_msg, script_tail):
    insert = insert.replace(repr(value), json.dumps(value, ensure_ascii=False))

editor = editor.replace(marker, marker + insert, 1)
editor_path.write_text(editor, encoding="utf-8")
print("Added compact AI Script model shortcuts to src/script_editor.rs")

# 2) Teach the Anthropic adapter that Fable 5.2 uses always-on adaptive thinking.
byok_path = Path("src/assistant/byok.rs")
byok = byok_path.read_text(encoding="utf-8")

old_adaptive = '    let is_adaptive_claude = m_lc.contains("4-6") || m_lc.contains("4.6");'
new_adaptive = '    let is_adaptive_claude = m_lc.contains("4-6") || m_lc.contains("4.6") || m_lc.contains("fable-5-2") || m_lc.contains("fable-5.2");'
if byok.count(old_adaptive) != 1:
    raise SystemExit("byok.rs: adaptive Claude detection changed; refusing an unsafe patch")
byok = byok.replace(old_adaptive, new_adaptive, 1)

old_match = '''    match effort {
        ReasoningEffort::Auto => {}
        ReasoningEffort::Off => {
            body["thinking"] = json!({ "type": "disabled" });
        }
        ReasoningEffort::Low | ReasoningEffort::Medium | ReasoningEffort::High | ReasoningEffort::Max => {
            if is_adaptive_claude {
                let eff = match effort {
                    ReasoningEffort::Low => "low",
                    ReasoningEffort::Medium => "medium",
                    ReasoningEffort::High => "high",
                    ReasoningEffort::Max => "max",
                    _ => "medium",
                };
                body["thinking"] = json!({ "type": "adaptive" });
                body["output_config"] = json!({ "effort": eff });
            } else {
                let budget: u32 = match effort {
                    ReasoningEffort::Low => 2_048,
                    ReasoningEffort::Medium => 8_192,
                    ReasoningEffort::High => 16_384,
                    ReasoningEffort::Max => 32_768,
                    _ => 8_192,
                };
                body["thinking"] = json!({ "type": "enabled", "budget_tokens": budget });
            }
        }
    }'''
new_match = '''    if is_adaptive_claude {
        // Claude Fable 5.2 requires adaptive thinking to remain enabled.
        let eff = match effort {
            ReasoningEffort::Auto | ReasoningEffort::High => "high",
            ReasoningEffort::Off | ReasoningEffort::Low => "low",
            ReasoningEffort::Medium => "medium",
            ReasoningEffort::Max => "max",
        };
        body["thinking"] = json!({ "type": "adaptive" });
        body["output_config"] = json!({ "effort": eff });
    } else {
        match effort {
            ReasoningEffort::Auto => {}
            ReasoningEffort::Off => {
                body["thinking"] = json!({ "type": "disabled" });
            }
            ReasoningEffort::Low | ReasoningEffort::Medium | ReasoningEffort::High | ReasoningEffort::Max => {
                let budget: u32 = match effort {
                    ReasoningEffort::Low => 2_048,
                    ReasoningEffort::Medium => 8_192,
                    ReasoningEffort::High => 16_384,
                    ReasoningEffort::Max => 32_768,
                    _ => 8_192,
                };
                body["thinking"] = json!({ "type": "enabled", "budget_tokens": budget });
            }
        }
    }'''
if byok.count(old_match) != 1:
    raise SystemExit("byok.rs: expected Anthropic thinking block changed; refusing an unsafe patch")
byok = byok.replace(old_match, new_match, 1)

old_context = '''        AssistantProvider::Anthropic => {
            if m.contains("1m") {
                1_000_000
            } else {
                200_000
            }
        }'''
new_context = '''        AssistantProvider::Anthropic => {
            if m.contains("1m") || m.contains("fable-5-2") || m.contains("fable-5.2") {
                1_000_000
            } else {
                200_000
            }
        }'''
if byok.count(old_context) != 1:
    raise SystemExit("byok.rs: context-window block changed; refusing an unsafe patch")
byok = byok.replace(old_context, new_context, 1)

old_openai = '''        AssistantProvider::OpenAI | AssistantProvider::Custom => {
            if m.contains("gpt-4.1") {'''
new_openai = '''        AssistantProvider::OpenAI | AssistantProvider::Custom => {
            if m.contains("gpt-6.3-astra") || m.contains("gpt-6-astra") {
                1_050_000
            } else if m.contains("gpt-4.1") {'''
if byok.count(old_openai) != 1:
    raise SystemExit("byok.rs: OpenAI context-window block changed; refusing an unsafe patch")
byok = byok.replace(old_openai, new_openai, 1)

old_max = '''        ReasoningEffort::Max => {
            if m.contains("gpt-5") || m.contains("codex") {
                Some("xhigh")
            } else {
                Some("high")
            }
        }'''
new_max = '''        ReasoningEffort::Max => {
            if m.contains("gpt-6.3-astra") || m.contains("gpt-6-astra") {
                Some("max")
            } else if m.contains("gpt-5") || m.contains("codex") {
                Some("xhigh")
            } else {
                Some("high")
            }
        }'''
if byok.count(old_max) != 1:
    raise SystemExit("byok.rs: OpenAI reasoning-effort block changed; refusing an unsafe patch")
byok = byok.replace(old_max, new_max, 1)

byok_path.write_text(byok, encoding="utf-8")
print("Configured Fable 5.2 adaptive thinking and current Astra context/reasoning metadata")
