#!/usr/bin/env python3
"""Apply the RuiOS branding/UI overlay to the pinned upstream working tree."""
from __future__ import annotations

import argparse
import json
import plistlib
import re
import shutil
from pathlib import Path


PALETTE = {
    "BG": (12, 10, 17),
    "PANEL": (15, 13, 22),
    "PANEL_ALT": (30, 25, 41),
    "PANEL_DARK": (21, 18, 30),
    "MENU_BAR": (16, 14, 23),
    "ACTIVE_TAB": (44, 35, 61),
    "DIVIDER": (54, 45, 72),
    "TEXT": (241, 238, 248),
    "TEXT_DIM": (159, 150, 177),
    "ACCENT": (153, 102, 255),
    "SELECT": (186, 142, 255),
    "SELECT_BG": (57, 39, 84),
    "HOVER_BG": (35, 29, 49),
    "HOVER_3D": (220, 199, 255),
    "FAINT_BG": (21, 18, 30),
    "WARN": (245, 196, 93),
    "ERROR": (244, 95, 112),
    "SUCCESS": (83, 211, 150),
    "SELECTION_TEXT": (255, 255, 255),
    "ON_ACCENT": (255, 255, 255),
    "DEVICE_BAR_BG": (10, 8, 15),
    "DEVICE_PILL_BG": (36, 31, 48),
    "DEVICE_PILL_OPEN_BG": (243, 240, 250),
    "DEVICE_FRAME_BODY": (0, 0, 0),
    "DEVICE_FRAME_BODY_GREY": (11, 10, 14),
    "DEVICE_SIDE_BUTTON": (42, 38, 50),
    "DEVICE_BEZEL_FEATURE": (26, 23, 32),
    "DEVICE_CHIP_BG": (34, 29, 45),
}
METRICS = {
    "CORNER_RADIUS_WINDOW": ("u8", "10"),
    "CORNER_RADIUS_WIDGET": ("u8", "7"),
    "ITEM_SPACING": ("[f32; 2]", "[8.0, 6.0]"),
    "BUTTON_PADDING": ("[f32; 2]", "[9.0, 4.0]"),
    "TAB_BAR_HEIGHT": ("f32", "30.0"),
    "DOCK_SEPARATOR_WIDTH": ("f32", "1.0"),
}

PROVIDER_PRESETS = [
    ("OpenAI", "https://api.openai.com/v1"),
    ("Groq", "https://api.groq.com/openai/v1"),
    ("OpenRouter", "https://openrouter.ai/api/v1"),
    ("DeepSeek", "https://api.deepseek.com/v1"),
    ("Together", "https://api.together.xyz/v1"),
    ("Fireworks", "https://api.fireworks.ai/inference/v1"),
    ("Cerebras", "https://api.cerebras.ai/v1"),
    ("Mistral", "https://api.mistral.ai/v1"),
    ("xAI", "https://api.x.ai/v1"),
    ("NVIDIA NIM", "https://integrate.api.nvidia.com/v1"),
    ("Ollama", "http://localhost:11434/v1"),
]


def patch_plist(path: Path) -> None:
    with path.open("rb") as handle:
        data = plistlib.load(handle)

    data["CFBundleDisplayName"] = "RuiOS"
    data["NSLocalNetworkUsageDescription"] = (
        "RuiOS uses the local network for Rojo/Argon File Sync "
        "and local development relays."
    )

    place_id = "com.ruios.roblox-place"
    model_id = "com.ruios.roblox-model"
    declarations = data.setdefault("UTImportedTypeDeclarations", [])
    wanted = {
        place_id: ("Roblox Place", ["rbxl", "rbxlx"]),
        model_id: ("Roblox Model", ["rbxm", "rbxmx"]),
    }

    declarations[:] = [
        entry for entry in declarations
        if entry.get("UTTypeDescription") not in ("Roblox Place", "Roblox Model")
        and entry.get("UTTypeIdentifier") not in (
            "com.Roblox.RobloxStudio-document",
            "io.github.rippelz.rustudio.model",
            place_id,
            model_id,
        )
    ]
    for identifier, (description, extensions) in wanted.items():
        declarations.append({
            "UTTypeIdentifier": identifier,
            "UTTypeDescription": description,
            "UTTypeConformsTo": ["public.data"],
            "UTTypeTagSpecification": {
                "public.filename-extension": extensions,
            },
        })

    document_types = data.setdefault("CFBundleDocumentTypes", [])
    document_types[:] = [
        entry for entry in document_types
        if entry.get("CFBundleTypeName") not in ("Roblox Place", "Roblox Model")
    ]
    for name, identifier in (
        ("Roblox Place", place_id),
        ("Roblox Model", model_id),
    ):
        document_types.append({
            "CFBundleTypeName": name,
            "CFBundleTypeRole": "Editor",
            "LSHandlerRank": "Alternate",
            "LSItemContentTypes": [identifier],
        })

    with path.open("wb") as handle:
        plistlib.dump(data, handle, sort_keys=False)


def patch_theme(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    for name, rgb in PALETTE.items():
        pattern = re.compile(
            rf"(pub const {re.escape(name)}: Color32 = Color32::from_rgb\()[^)]*(\);)"
        )
        replacement = rf"\g<1>{rgb[0]}, {rgb[1]}, {rgb[2]}\g<2>"
        source, count = pattern.subn(replacement, source, count=1)
        if count != 1:
            expected = (
                f"pub const {name}: Color32 = "
                f"Color32::from_rgb({rgb[0]}, {rgb[1]}, {rgb[2]});"
            )
            if expected not in source:
                raise RuntimeError(f"Could not patch theme token {name} in {path}")

    for name, (declared_type, value) in METRICS.items():
        pattern = re.compile(
            rf"(pub const {re.escape(name)}: {re.escape(declared_type)} = )[^;]+;"
        )
        expected = f"pub const {name}: {declared_type} = {value};"
        source, count = pattern.subn(rf"\g<1>{value};", source, count=1)
        if count != 1 and expected not in source:
            raise RuntimeError(f"Could not patch theme metric {name} in {path}")

    source = source.replace(
        "Original compile-time Studio Dark default tokens",
        "RuiOS Midnight compile-time default tokens",
    ).replace(
        "Exact default Studio Dark palette",
        "Exact RuiOS Midnight palette",
    )
    path.write_text(source, encoding="utf-8")


def patch_assistant_ui(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    if "Quick provider presets" in source:
        return

    anchor = (
        "                                    if prov == AssistantProvider::OpenAI {\n"
        "                                        ui.add_space(6.0);\n"
    )
    insertion = """                                    if prov == AssistantProvider::OpenAI {
                                        ui.label(
                                            RichText::new("Quick provider presets")
                                                .size(10.5)
                                                .color(text_muted()),
                                        );
                                        ui.add_space(3.0);
                                        ui.horizontal_wrapped(|ui| {
                                            for (label, url) in [
"""
    insertion += "".join(
        f"                                                ({json.dumps(label)}, {json.dumps(url)}),\n"
        for label, url in PROVIDER_PRESETS
    )
    insertion += """                                            ] {
                                                if ui.small_button(label).clicked() {
                                                    self.assistant.byok.openai_base_url =
                                                        url.to_owned();
                                                    self.assistant.byok.openai_model.clear();
                                                    changed = true;
                                                    refresh_now = true;
                                                }
                                            }
                                        });
                                        ui.add_space(6.0);
"""
    if anchor not in source:
        raise RuntimeError(f"Could not locate OpenAI-compatible settings block in {path}")
    source = source.replace(anchor, insertion, 1)
    path.write_text(source, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", required=True, type=Path)
    parser.add_argument("--icon", required=True, type=Path)
    args = parser.parse_args()

    upstream = args.upstream.resolve()
    icon = args.icon.resolve()
    required = [
        upstream / "Cargo.toml",
        upstream / "tools/ios/Info.plist",
        upstream / "src/assistant/ui.rs",
        upstream / "crates/rustudio-engine/src/theme.rs",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Upstream checkout is incomplete:\n" + "\n".join(missing))
    if not icon.is_file():
        raise SystemExit(f"RuiOS app icon not found: {icon}")

    patch_plist(upstream / "tools/ios/Info.plist")
    patch_theme(upstream / "crates/rustudio-engine/src/theme.rs")
    patch_assistant_ui(upstream / "src/assistant/ui.rs")
    shutil.copyfile(icon, upstream / "assets/icons/rustudio-1024.png")

    with (upstream / "tools/ios/Info.plist").open("rb") as handle:
        plist = plistlib.load(handle)
    declared = {
        extension.lower()
        for item in plist.get("UTImportedTypeDeclarations", [])
        for extension in item.get("UTTypeTagSpecification", {}).get(
            "public.filename-extension", []
        )
    }
    expected = {"rbxl", "rbxlx", "rbxm", "rbxmx"}
    missing_extensions = sorted(expected - declared)
    if missing_extensions:
        raise SystemExit("Missing Roblox file extensions: " + ", ".join(missing_extensions))

    ui = (upstream / "src/assistant/ui.rs").read_text(encoding="utf-8")
    missing_presets = [
        name for name, _ in PROVIDER_PRESETS
        if f'("{name}"' not in ui
    ]
    if missing_presets:
        raise SystemExit("AI endpoint presets were not applied: " + ", ".join(missing_presets))

    bridge = (upstream / "tools/ios/Sources/IosBridge.swift").read_text(encoding="utf-8")
    required_input_traits = [
        "func configureTextInputTraitsIfNeeded",
        "installInputHooksIfNeeded()",
        "autocapitalizationType",
        "autocorrectionType",
        "spellCheckingType",
        "smartQuotesType",
        "smartDashesType",
        "smartInsertDeleteType",
    ]
    missing_input_traits = [token for token in required_input_traits if token not in bridge]
    if missing_input_traits:
        raise SystemExit(
            "The iOS text-input bridge is missing required keyboard handling: "
            + ", ".join(missing_input_traits)
        )

    print("RuiOS branding, theme, AI presets, Roblox formats and iOS text input checks passed.")


if __name__ == "__main__":
    main()
