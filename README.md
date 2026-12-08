# RuiOS

RuiOS is a maintained, branded workspace for the Rustudio-based Roblox place editor.

This repository keeps the platform sources pinned and separate so Android-specific engine changes do not silently overwrite the iOS bridge or iOS build configuration.

## Source layout

- `runtime/android` — [GoyDevv/Rustudio-Android](https://github.com/GoyDevv/Rustudio-Android), pinned to commit `643521a4d955eee71f09c64f8d213a0286d228c9`.
- `runtime/ios-upstream` — [rustudio-org/rustudio](https://github.com/rustudio-org/rustudio), pinned to commit `b4a42338a54638434e524ca5ad2a96285d0176b5`. This source contains the iOS/iPadOS project, UIKit bridge, and IPA workflow.

These are Git submodules, not copied files. Clone with `git clone --recurse-submodules https://github.com/itzmnyzzzXD/ruios.git`, or run `git submodule update --init --recursive` after cloning.

## RuiOS changes

The `branding/`, `scripts/`, and `.github/workflows/` directories in this repository hold RuiOS-owned changes and build automation. The iOS build wrapper applies branding to a temporary working copy of the upstream iOS source before compiling; it does not rename internal Rust crate symbols or edit the pinned upstream repository.

## Roblox file formats

The upstream document layer recognizes standard Roblox file formats:

- Places: `.rbxl` (binary) and `.rbxlx` (XML)
- Models: `.rbxm` (binary) and `.rbxmx` (XML)

The spelling `.rblxl` is not a standard Roblox extension; this repository validates the standard `.rbxl` spelling and its XML counterpart `.rbxlx`. The iOS document picker also registers these formats.

## iOS / iPadOS

The iOS app lives in the official upstream submodule under `runtime/ios-upstream/tools/ios`. A macOS GitHub Actions runner is required to compile its Rust static library and Xcode project. Use the **RuiOS iOS IPA** workflow to build an unsigned/ad-hoc-signed sideloading IPA. This is not an App Store-signed build.

## AI providers

The upstream assistant already supports Roblox Assistant, Anthropic, OpenAI-compatible Chat Completions, and Google Gemini. Its OpenAI-compatible endpoint can connect to services such as Groq, OpenRouter, DeepSeek, Together, Cerebras, and compatible local servers by setting the provider's base URL, API key, and model. RuiOS keeps API keys user-supplied; never commit keys to this repository.

## Licensing and attribution

This project combines GPL-licensed upstream projects. The Android fork identifies its modifications as **GPL-3.0-or-later**; the official upstream identifies its work as **GPL-3.0-only**. Each source keeps its own license and attribution files in its submodule. RuiOS's own modifications are distributed under GPL-3.0-or-later. See `LICENSE` and each submodule's license for the applicable terms.

RuiOS is independent and is not affiliated with, endorsed by, or supported by Roblox Corporation.
