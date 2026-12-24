# Rustudio AI model integration

## OpenRouter Free Router (no inference charge)

The Android build adds a selectable **OpenRouter Free (0 cost)** provider preset:

- Provider name: `OpenRouter Free (0 cost)`
- API base URL: `https://openrouter.ai/api/v1`
- Model ID: `openrouter/free`
- API mode: OpenAI Chat Completions
- API key: blank by default; enter your own free OpenRouter API key in Rustudio.

This uses OpenRouter's free-model router. It automatically selects an available free model that supports the request features, including tool calling where supported. The preset does not include a paid model fallback. Keep the model ID exactly `openrouter/free`; do not replace it with a paid model name.

OpenRouter currently lists a free allowance of 50 requests per day and 20 requests per minute for free-model usage on accounts that have not purchased credits. Free models can be rate-limited, busy, changed, or unavailable, and quality/speed may vary. The model inference price for the free router is $0; no credit purchase or payment method is required for this free route. An OpenRouter account and API key are still required.

Official references:
- Free Models Router: https://openrouter.ai/openrouter/free
- Free model limits: https://openrouter.ai/docs/api_reference/limits
- Free router guide: https://openrouter.ai/docs/cookbook/get-started/free-models-router-playground

## Enable the free AI provider on Android

1. Create a free OpenRouter account at https://openrouter.ai/.
2. Create an API key from the OpenRouter dashboard: https://openrouter.ai/settings/keys.
3. Open Rustudio and open Assistant provider settings.
4. Select **OpenRouter Free (0 cost)**.
5. Paste the API key into that provider's key field and save.
6. Keep the model set to `openrouter/free`, then send a small test prompt.

The model runs remotely, so an internet connection is required. The key is a credential: do not share it or put it in screenshots. Do not add paid fallback models if you need to keep usage free.

## What this provider does and does not do

- The preset routes Assistant text/code requests through OpenRouter's free model router.
- The router chooses among free models that fit the request. It does not lock Rustudio to one fixed model, so response quality and availability can change.
- OpenRouter says the router filters for required features such as tool calling and image understanding. Whether an image or tool actually reaches the model also depends on Rustudio's request implementation and available Assistant tools.
- This does not embed model weights in the APK and does not provide offline AI.
- The built-in Roblox Assistant remains a separate provider with its own Roblox session/network requirements.
- The Vietnamese-first Luau prompt augmentation remains in place for the built-in Roblox Assistant. Verify separately whether custom-provider requests receive the same prompt before claiming identical behavior.
- The former GPT-6.3 Astra paid API preset has been removed from this integration. OpenRouter Free does not make Astra itself free; it uses separate free models.

## 3D, materials, textures, effects and animation

Rustudio 0.11.4 contains native procedural model, mesh, material and texture generation paths plus an Animation Editor. The existing Assistant can use Roblox's own generation backend for supported tools when those tools are exposed and the required Roblox session/network access is available.

Hunyuan3D 2.1 and Wan 2.1 are not embedded in the APK and are not connected as working Rustudio providers. They need separate GPU inference runtimes and asset import workflows. Do not label them integrated until the runtime, asset import path, and end-to-end tests exist.
