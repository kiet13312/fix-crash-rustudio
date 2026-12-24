# Rustudio AI model integration

## GPT-6.3 Astra provider preset

The Android build adds a selectable **GPT-6.3 Astra (OpenAI API)** custom provider in the Rustudio Assistant settings:

- Provider name: `GPT-6.3 Astra (OpenAI API)`
- API base URL: `https://api.openai.com/v1`
- Model ID: `gpt-6.3-astra`
- API mode: OpenAI Chat Completions
- API key: intentionally blank; the user must enter their own key in Rustudio.

This is a real connection profile for the official OpenAI API model, not bundled Astra weights and not a free/offline copy of the ChatGPT model. The user must have API access and billing enabled. API usage is billed separately from a ChatGPT subscription. Never hard-code an API key in the APK or repository.

Official model documentation: https://developers.openai.com/api/docs/models/gpt-6.3-astra

## Enable Astra on Android

1. Open Rustudio and open Assistant provider settings.
2. Select **GPT-6.3 Astra (OpenAI API)**.
3. Enter an OpenAI API key created for a project with API billing enabled.
4. Save the provider and send a small test prompt before using it for larger tasks.

The model runs remotely through OpenAI; it does not run locally on the Android phone. No Ollama installation or computer is required. An internet connection is required. API usage can incur charges.

## What the provider does and does not do

- The custom provider connects Assistant text/code requests to the specified Astra model.
- The provider preset alone does not add Astra model weights to Rustudio.
- The provider preset does not guarantee that Rustudio exposes every OpenAI API tool, image generation, or video generation feature. Those require explicit client-side tool and media integration.
- The built-in Roblox Assistant still has its own provider and session requirements.
- The Vietnamese-first Luau prompt augmentation remains in place for the built-in Roblox Assistant. Verify whether custom-provider requests also receive the same prompt before claiming equivalent behavior.

## 3D, materials, textures, effects and animation

Rustudio 0.11.4 contains native procedural model, mesh, material and texture generation paths plus an Animation Editor. The existing Assistant can use Roblox's own generation backend for supported tools when those tools are exposed and the required Roblox session/network access is available.

Hunyuan3D 2.1 and Wan 2.1 are not embedded in the APK and are not connected as working Rustudio providers. They need separate GPU inference runtimes and import workflows. Do not label them integrated until the runtime, asset import path, and end-to-end tests exist.
