# Rustudio AI model integration

## Integrated in the Android build

- The built-in Roblox Assistant receives Vietnamese-first Luau instructions and guidance to use available generation tools instead of inventing unsupported capabilities.
- A selectable custom provider preset is added for **Qwen2.5-Coder 1.5B through Ollama**:
  - OpenAI-compatible base URL: `http://127.0.0.1:11434/v1`
  - Model: `qwen2.5-coder:1.5b`
  - API key: empty for a local Ollama server.
- The preset is a connection profile only. The model weights are not embedded in the APK; Ollama downloads and runs them separately.

## Enable Qwen on a computer

1. Install Ollama on a supported computer.
2. Run `ollama pull qwen2.5-coder:1.5b`.
3. Start Ollama and select **Qwen2.5-Coder 1.5B (Ollama local)** in Rustudio's Assistant provider settings.
4. If Rustudio runs on Android while Ollama runs on a computer, replace `127.0.0.1` in the custom provider's base URL with the computer's LAN IP and allow port `11434` through the computer firewall. Do not expose this unauthenticated endpoint to the public internet.

The user's Windows computer with 2 GB RAM is below a sensible practical target for this model. The ZTE Blade A35 should not be expected to run Ollama locally. A separate, more capable computer on the same network is required for this preset.

## 3D, materials, textures, effects and animation

Rustudio 0.11.4 already contains native procedural model, mesh, material and texture generation tool paths, plus an Animation Editor. The built-in Roblox Assistant can use Roblox's own generation backend for supported generation tools. These are distinct from Qwen and may require a signed-in Roblox session and network access.

## Not bundled or falsely advertised

Hunyuan3D 2.1 and Wan 2.1 are **not** embedded in the APK and are **not yet connected as working Rustudio providers**. They require a separate GPU inference runtime (commonly ComfyUI or their own runtime), substantial disk space and GPU memory. Wan generates video; converting arbitrary generated video into editable Roblox keyframe animation is a separate task. This repository must not label either model as integrated until a real runtime connector, import path and end-to-end tests exist.

No model weights are downloaded during APK build. This keeps all four Android APK variants from becoming multi-gigabyte downloads and avoids pretending that GPU-heavy models can run on low-memory phones.
