"""
Theme definitions and helpers.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from version import DEFAULT_THEME, SUPPORTED_THEME_MODES

@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    appearance: str
    bg_root: str
    bg_panel: str
    bg_card: str
    bg_input: str
    border: str
    accent: str
    accent_2: str
    success: str
    warning: str
    danger: str
    text: str
    text_dim: str
    text_muted: str
    glow: str
    chart: str
    sidebar: str
    sidebar_active: str
    banner: str
    topbar: str


THEMES: Dict[str, Theme] = {
    "guardian": Theme(
        id="guardian",
        name="Guardian",
        appearance="dark",
        bg_root="#060912",
        bg_panel="#0f1520",
        bg_card="#151d2a",
        bg_input="#0b1118",
        border="#253246",
        accent="#00b8ff",
        accent_2="#4fd8ff",
        success="#45e07f",
        warning="#ffb84a",
        danger="#ff5b6e",
        text="#f5f7fa",
        text_dim="#aab7c6",
        text_muted="#748394",
        glow="#1b4e7a",
        chart="#00c8ff",
        sidebar="#0b1118",
        sidebar_active="#0f2a40",
        banner="#0d131d",
        topbar="#0b1118",
    ),
    "samurai_red": Theme(
        id="samurai_red",
        name="Samurai Red",
        appearance="dark",
        bg_root="#090709",
        bg_panel="#120b10",
        bg_card="#1a1116",
        bg_input="#100b0e",
        border="#3b1a22",
        accent="#ff4d4d",
        accent_2="#ff7777",
        success="#45e07f",
        warning="#ffb84a",
        danger="#ff5b6e",
        text="#fff3f3",
        text_dim="#d9b8bd",
        text_muted="#ab8088",
        glow="#7b202a",
        chart="#ff4d4d",
        sidebar="#10070b",
        sidebar_active="#3a141d",
        banner="#13080c",
        topbar="#10070b",
    ),
    "cyber_blue": Theme(
        id="cyber_blue",
        name="Cyber Blue",
        appearance="dark",
        bg_root="#07101d",
        bg_panel="#0d1726",
        bg_card="#132338",
        bg_input="#0b1321",
        border="#24507e",
        accent="#3aaeff",
        accent_2="#88d8ff",
        success="#45e07f",
        warning="#ffb84a",
        danger="#ff5b6e",
        text="#eef9ff",
        text_dim="#b4cde1",
        text_muted="#7f9bb5",
        glow="#24507e",
        chart="#3aaeff",
        sidebar="#07101d",
        sidebar_active="#173b5f",
        banner="#09131e",
        topbar="#08111c",
    ),
    "zen_black": Theme(
        id="zen_black",
        name="Zen Black",
        appearance="dark",
        bg_root="#050507",
        bg_panel="#0f0f12",
        bg_card="#17181d",
        bg_input="#0b0b0d",
        border="#2b2d33",
        accent="#f0f0f0",
        accent_2="#d8d8d8",
        success="#72d081",
        warning="#d1af65",
        danger="#db6472",
        text="#f7f7f7",
        text_dim="#bbbbbb",
        text_muted="#838383",
        glow="#3a3a3a",
        chart="#f0f0f0",
        sidebar="#0a0a0c",
        sidebar_active="#26262c",
        banner="#0b0b0d",
        topbar="#0a0a0c",
    ),
    "neon_purple": Theme(
        id="neon_purple",
        name="Neon Purple",
        appearance="dark",
        bg_root="#090610",
        bg_panel="#12101b",
        bg_card="#1a1424",
        bg_input="#0f0b15",
        border="#3f2a56",
        accent="#c36dff",
        accent_2="#f39cff",
        success="#45e07f",
        warning="#ffb84a",
        danger="#ff5b6e",
        text="#fbf7ff",
        text_dim="#d6c6e7",
        text_muted="#9f88b5",
        glow="#522d7c",
        chart="#c36dff",
        sidebar="#0d0915",
        sidebar_active="#311d46",
        banner="#100b17",
        topbar="#0d0915",
    ),
    "matrix": Theme(
        id="matrix",
        name="Matrix",
        appearance="dark",
        bg_root="#020503",
        bg_panel="#08120a",
        bg_card="#0f1b10",
        bg_input="#071008",
        border="#103a18",
        accent="#2cf66b",
        accent_2="#7bff99",
        success="#45e07f",
        warning="#c9f65a",
        danger="#ff5b6e",
        text="#ecffee",
        text_dim="#a8d7af",
        text_muted="#6a9671",
        glow="#0d4f1b",
        chart="#2cf66b",
        sidebar="#020503",
        sidebar_active="#113118",
        banner="#071008",
        topbar="#020503",
    ),
    "white_frost": Theme(
        id="white_frost",
        name="White Frost",
        appearance="light",
        bg_root="#eef3f8",
        bg_panel="#f7fafc",
        bg_card="#ffffff",
        bg_input="#eef3f8",
        border="#c8d3df",
        accent="#258cff",
        accent_2="#62b4ff",
        success="#2ea44f",
        warning="#c9972e",
        danger="#d0445f",
        text="#13202d",
        text_dim="#435465",
        text_muted="#6c7d8f",
        glow="#d8e9ff",
        chart="#258cff",
        sidebar="#f2f6fb",
        sidebar_active="#dcecff",
        banner="#f7fafc",
        topbar="#f2f6fb",
    ),
    "amoled": Theme(
        id="amoled",
        name="AMOLED",
        appearance="dark",
        bg_root="#000000",
        bg_panel="#070707",
        bg_card="#0d0d0d",
        bg_input="#050505",
        border="#202020",
        accent="#ff3131",
        accent_2="#ff6b6b",
        success="#32d26f",
        warning="#d6a43d",
        danger="#ff5b6e",
        text="#ffffff",
        text_dim="#c9c9c9",
        text_muted="#787878",
        glow="#330000",
        chart="#ff3131",
        sidebar="#000000",
        sidebar_active="#201010",
        banner="#060606",
        topbar="#000000",
    ),
}

THEME_LABEL_KEYS = {
    "guardian": "theme_guardian",
    "samurai_red": "theme_samurai_red",
    "cyber_blue": "theme_cyber_blue",
    "zen_black": "theme_zen_black",
    "neon_purple": "theme_neon_purple",
    "matrix": "theme_matrix",
    "white_frost": "theme_white_frost",
    "amoled": "theme_amoled",
}


def get_theme(theme_id: str | None) -> Theme:
    return THEMES.get(theme_id or DEFAULT_THEME, THEMES[DEFAULT_THEME])


def list_themes() -> list[Theme]:
    return list(THEMES.values())


def theme_choices() -> list[str]:
    return list(THEMES.keys())


def appearance_for(theme_id: str) -> str:
    return get_theme(theme_id).appearance


def clamp_theme_id(theme_id: str | None) -> str:
    if theme_id in THEMES:
        return theme_id
    return DEFAULT_THEME


# Backward-compatible aliases for older modules.
_DEFAULT_THEME = THEMES[DEFAULT_THEME]
ACCENT = _DEFAULT_THEME.accent
ACCENT_HOVER = _DEFAULT_THEME.accent_2
AMBER = _DEFAULT_THEME.warning
GREEN = _DEFAULT_THEME.success
RED = _DEFAULT_THEME.danger
TEXT = _DEFAULT_THEME.text
TEXT_DIM = _DEFAULT_THEME.text_dim
TEXT_MUTED = _DEFAULT_THEME.text_muted
BG_ROOT = _DEFAULT_THEME.bg_root
BG_PANEL = _DEFAULT_THEME.bg_panel
BG_CARD = _DEFAULT_THEME.bg_card
BG_INPUT = _DEFAULT_THEME.bg_input
BORDER = _DEFAULT_THEME.border

def theme_label_key(theme_id: str) -> str:
    return THEME_LABEL_KEYS.get(theme_id, "theme_custom")
