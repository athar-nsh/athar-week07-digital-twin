"""The look of the page: colours, identity panel and CSS. No agent logic here."""

from __future__ import annotations

import base64

import gradio as gr

import config

ASSETS = config.BASE_DIR / "assets"
AVATAR = str(ASSETS / "avatar.png")

INK, PANEL, LINE = "#00000c", "#0a0a22", "#25265a"
TEXT, MUTED = "#eceefe", "#a9aed6"
BLUE, VIOLET, AMBER = "#4f8dff", "#9a5bff", "#ffb066"

_colors = {
    "body_background_fill": INK,
    "body_text_color": TEXT,
    "body_text_color_subdued": MUTED,
    "background_fill_primary": INK,
    "background_fill_secondary": PANEL,
    "block_background_fill": "transparent",
    "block_border_color": LINE,
    "border_color_primary": LINE,
    "border_color_accent": BLUE,
    "input_background_fill": PANEL,
    "input_border_color": LINE,
    "input_border_color_focus": BLUE,
    "input_placeholder_color": MUTED,
    "color_accent_soft": "#1b1d57",
    "button_secondary_background_fill": PANEL,
    "button_secondary_text_color": TEXT,
}
# The same values for light and dark mode, so the page always looks the same.
THEME = gr.themes.Base(font=[gr.themes.GoogleFont("Alexandria"), "Segoe UI", "Tahoma", "sans-serif"]).set(
    **_colors, **{f"{name}_dark": value for name, value in _colors.items()}
)

CSS = f"""
.gradio-container {{ max-width: 1240px !important; margin: 0 auto !important; }}
#layout {{ gap: 40px; align-items: stretch; }}

#identity {{ padding: 8px 0 0; }}
.twin-emblem {{
  display: block; width: 100%; max-width: 400px; margin: 0 auto 4px;
  -webkit-mask-image: linear-gradient(90deg, transparent, #000 9%, #000 91%, transparent), linear-gradient(transparent, #000 8%, #000 90%, transparent);
  mask-image: linear-gradient(90deg, transparent, #000 9%, #000 91%, transparent), linear-gradient(transparent, #000 8%, #000 90%, transparent);
  -webkit-mask-composite: source-in; mask-composite: intersect;
}}
.twin-name {{ margin: 0; font-size: 30px; line-height: 1.25; font-weight: 600; color: {TEXT}; }}
.twin-name-ar {{ margin: 4px 0 0; font-size: 22px; line-height: 1.5; font-weight: 500; text-align: left; }}
.twin-name-ar, .twin-name-ar bdi {{ color: {AMBER} !important; }}
.twin-role {{ margin: 12px 0 0; font-size: 15px; line-height: 1.6; color: {MUTED}; }}
.twin-intro {{ margin: 20px 0 0; padding-top: 20px; border-top: 1px solid {LINE}; font-size: 16px; line-height: 1.7; color: {TEXT}; }}
.twin-note {{ margin: 12px 0 0; font-size: 13px; line-height: 1.65; color: {MUTED}; }}

/* Arabic and English messages each follow their own direction. */
#twin-chat .message p, #twin-chat .message li {{ unicode-bidi: plaintext; text-align: start; line-height: 1.75; }}
#twin-chat .message .prose {{ opacity: 1 !important; }}
#twin-chat .message, #twin-chat .message p, #twin-chat .message li {{ color: {TEXT} !important; }}
#twin-chat .message .message {{ background: transparent !important; border: 0 !important; }}
#twin-chat .message.user {{ background: linear-gradient(120deg, #1c3f9e, #5a2fb8) !important; border: 0 !important; color: #fff !important; }}
#twin-chat .bot.message {{ background: {PANEL} !important; border: 1px solid {LINE} !important; }}
#twin-chat .bot.message .message, #twin-chat .user.message .message {{ background: transparent !important; border: 0 !important; }}
#twin-chat {{ border: 1px solid {LINE} !important; border-radius: 16px !important; }}
#twin-chat .example {{ background: {PANEL} !important; border: 1px solid {LINE} !important; border-radius: 12px !important; }}
#twin-chat .example:hover {{ border-color: {BLUE} !important; }}
#layout .gr-group, #layout .styler, #layout .form {{ background: {PANEL} !important; border-radius: 14px !important; }}
#twin-input textarea {{ unicode-bidi: plaintext; font-size: 16px; }}
#twin-input button {{ background: linear-gradient(120deg, {BLUE}, {VIOLET}) !important; color: #fff !important; }}
button:focus-visible, textarea:focus-visible {{ outline: 2px solid {AMBER} !important; outline-offset: 2px; }}

@media (max-width: 800px) {{
  #layout {{ gap: 20px; }}
  .twin-emblem {{ max-width: 230px; }}
  .twin-name {{ font-size: 25px; }}
  .twin-name-ar {{ font-size: 19px; }}
}}
"""


def identity_html() -> str:
    """The panel beside the chat: emblem, name, role and what the page is."""
    emblem = base64.b64encode((ASSETS / "emblem.webp").read_bytes()).decode("ascii")
    return f"""
<img class="twin-emblem" src="data:image/webp;base64,{emblem}" alt="The letter N drawn as a neural network">
<h1 class="twin-name">Dr. Noha El-Shoafy</h1>
<p class="twin-name-ar" lang="ar"><bdi>د. نهى الشعافي</bdi></p>
<p class="twin-role">Lecturer in Computer Science<br>Matrouh University, Egypt</p>
<p class="twin-intro">Ask my digital twin about my research, teaching and community work, in Arabic or English.</p>
<p class="twin-note">This is an AI assistant that answers from a short bio. It is not a real person and can make mistakes.
Questions it cannot answer, and contact details you choose to leave, are sent to me.</p>
"""
