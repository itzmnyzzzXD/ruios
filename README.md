# RuiOS

RuiOS is a branded iOS/iPadOS build layer for the Rustudio Roblox editor, with the Android Rustudio fork preserved alongside the upstream source.

## Source layout

- **sources/rustudio-upstream** — official Rustudio source, pinned to `b4a42338a54638434e524ca5ad2a96285d0176b5`. This contains the iOS host app, Rust engine, document bridge, Assistant and IPA build script.
- **sources/android-fork** — GoyDevv's Android fork, pinned to `643521a4d955eee71f09c64f8d213a0286d228c9`. Its Android-specific backend, platform code and license remain intact.

These are intentionally separate Git submodules. The Android fork and upstream have diverged; flattening one over the other would discard platform-specific changes and make it harder to trace upstream fixes. RuiOS applies its branding and UI changes reproducibly to the iOS working tree at build time.

## Get the full source

Clone with submodules:

    git clone --recurse-submodules https://github.com/itzmnyzzzXD/ruios.git
    cd ruios

Or, from an existing clone:

    ./scripts/bootstrap.sh

## Build an unsigned/sideloadable iOS IPA

Requirements: macOS with Xcode command-line tools, Rust stable, Python 3, XcodeGen and librsvg.

    brew install xcodegen librsvg
    rustup toolchain install stable
    ./scripts/build-ios.sh

The script renders the RuiOS icon, applies the RuiOS app identity and theme, adds the AI endpoint presets, checks the Roblox document declarations, and invokes the upstream iOS bundle builder. The IPA is written under:

    sources/rustudio-upstream/target/ios/

The bundle is unsigned for App Store distribution. It is intended to be signed by a sideloading tool with the user's own signing identity before installation. No Apple certificate or provisioning profile is included.

The GitHub Actions workflow also builds the device IPA on pushes to main and on manual dispatch, then uploads it as the **ruios-ios-ipa** artifact.

## Roblox files

RuiOS registers and accepts all four standard Roblox place/model extensions:

- `.rbxl` — binary place
- `.rbxlx` — XML place
- `.rbxm` — binary model
- `.rbxmx` — XML model

The upstream iOS bridge already imports those extensions from the Files app and moves incoming documents into its Imported folder. The RuiOS preparation script preserves and verifies those declarations.

## AI providers

The Assistant keeps its existing OpenAI-compatible request implementation. RuiOS adds one-tap endpoint presets for OpenAI, Groq, OpenRouter, DeepSeek, Together AI, Fireworks, Cerebras, Mistral, xAI, NVIDIA NIM and local Ollama. The selected service still uses the existing API-key and model fields; select the model exposed by that service's models endpoint. The preset only sets the endpoint URL and does not supply an API key.

Anthropic and Google Gemini remain separate built-in providers.

## RuiOS visual identity

The app icon source is in **branding/RuiOS-AppIcon.svg**. The build script renders it as the 1024×1024 iOS app icon. The global editor palette and shared layout metrics are changed to the RuiOS Midnight charcoal/violet theme with softer panel corners, wider spacing and taller tabs, while leaving the engine's editing, rendering, physics and file-format logic in the upstream source. The pre-build check also verifies that the iOS keyboard bridge keeps its text-entry hooks and code-friendly input traits.

## License and attribution

The Android fork and upstream source retain their original license and attribution files inside their respective submodules. Do not remove those notices when making or distributing a derived build. See **LICENSES/README.md**.
