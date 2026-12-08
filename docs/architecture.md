# RuiOS architecture and integration boundaries

## Why the two sources are separate

The Android fork and current official upstream are not interchangeable snapshots. They have divergent Rust code, Android lifecycle/platform integrations, iOS host code and different patches to shared engine crates. The root repository therefore records two independent Git links:

| Path | Pinned commit | Purpose |
|---|---|---|
| sources/android-fork | 643521a4d955eee71f09c64f8d213a0286d228c9 | Android fork and its platform-specific backend |
| sources/rustudio-upstream | b4a42338a54638434e524ca5ad2a96285d0176b5 | Current engine, iOS bridge, AI Assistant and native IPA script |

This preserves both complete trees and their original licenses. It does not pretend the two source histories have already been merged into one shared Rust workspace.

## RuiOS overlay

The scripts directory contains the reproducible overlay applied to the upstream working tree before building:

- iOS app display name and bundle identifier are set to RuiOS.
- The generated RuiOS app icon replaces the upstream 1024px iOS icon only in the build working tree.
- Roblox document types are registered for rbxl, rbxlx, rbxm and rbxmx.
- The editor's central palette defaults are changed to RuiOS Midnight.
- The Assistant's existing OpenAI-compatible configuration receives named endpoint presets.

The pre-build audit verifies that the existing iOS text-input hooks and code-friendly keyboard traits remain present. The overlay deliberately does not replace the Rust execution, scene graph, renderer, physics, signing, persistence, or iOS bridge logic.

## AI provider behavior

All endpoint presets use the existing OpenAI-compatible Chat Completions implementation. The same API key and model fields are reused, and the model list is fetched from the selected endpoint. Groq, OpenRouter, DeepSeek, Together, Fireworks, Cerebras, Mistral, xAI, NVIDIA NIM and Ollama are endpoint presets, not separate protocol implementations.

Anthropic and Gemini remain separate providers. Do not put API keys in source files, commits, issue posts or workflow YAML.

## Build validation

The iOS build requires macOS/Xcode. A non-macOS environment cannot produce or certify a valid iOS IPA. The repository workflow is the verification path: it checks out both submodules recursively, applies the RuiOS overlay, builds the native static library and unsigned IPA, validates the output, and uploads the artifact.
