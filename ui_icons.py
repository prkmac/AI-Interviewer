"""Shared DOMPurify-safe vector icons and AI Interviewer brand emblem.

Streamlit's st.html() sanitizes HTML with DOMPurify USE_PROFILES: {html: true},
which strips inline <svg> tags. Rendering SVGs as base64 data-URI <img> tags
preserves crisp vector rendering across the landing, auth, and dashboard views.
"""

import base64


def _svg_img(
    inner_svg: str,
    width: int,
    height: int,
    *,
    stroke: str = "none",
    fill: str = "none",
    stroke_width: float = 2.0,
    alt: str = "",
    extra_style: str = "",
) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 24 24" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round">'
        f"{inner_svg}</svg>"
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    style = f"display:block;flex-shrink:0;{extra_style}"
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" alt="{alt}" style="{style}">'
    )


def brand_logo_img(size: int = 22) -> str:
    """Crisp AI Interviewer emblem: speech-frame + voice waveform + AI spark."""
    inner = (
        # Rounded conversation frame
        '<path d="M5 4h11a3 3 0 0 1 3 3v7a3 3 0 0 1-3 3h-5.5L6.5 20.5V17H5a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3z" '
        'fill="rgba(255,255,255,0.14)" stroke="#FFFFFF" stroke-width="1.8"/>'
        # Voice waveform bars inside
        '<line x1="7.5" y1="9.5" x2="7.5" y2="12.5" stroke="#FFFFFF" stroke-width="2"/>'
        '<line x1="10.8" y1="7.5" x2="10.8" y2="14.5" stroke="#FFFFFF" stroke-width="2"/>'
        '<line x1="14.1" y1="9" x2="14.1" y2="13" stroke="#FFFFFF" stroke-width="2"/>'
        # AI intelligence spark at top-right
        '<path d="M19.5 2.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z" '
        'fill="#93C5FD" stroke="none"/>'
    )
    return _svg_img(inner, size, size, alt="AI Interviewer logo")


def icon_menu(color: str = "#102A56", size: int = 20) -> str:
    inner = (
        '<line x1="4" y1="7" x2="20" y2="7"/>'
        '<line x1="4" y1="12" x2="20" y2="12"/>'
        '<line x1="4" y1="17" x2="20" y2="17"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_clock(color: str = "#2563EB", size: int = 16) -> str:
    inner = '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_file_text(color: str = "#2563EB", size: int = 16) -> str:
    inner = (
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<polyline points="14 2 14 8 20 8"/>'
        '<line x1="8" y1="13" x2="16" y2="13"/>'
        '<line x1="8" y1="17" x2="13" y2="17"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_check_circle(color: str = "#2563EB", size: int = 16) -> str:
    inner = '<circle cx="12" cy="12" r="9"/><polyline points="9 12 11.2 14.2 15.5 9.8"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_check(color: str = "#2563EB", size: int = 13) -> str:
    inner = '<polyline points="20 6 9 17 4 12"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.5)


def icon_video(color: str = "#2563EB", size: int = 18) -> str:
    inner = (
        '<rect x="2" y="6" width="14" height="12" rx="2"/>'
        '<polygon points="16 10 22 7 22 17 16 14 16 10"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_message(color: str = "#2563EB", size: int = 18) -> str:
    inner = '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_chart(color: str = "#2563EB", size: int = 18) -> str:
    inner = (
        '<line x1="18" y1="20" x2="18" y2="10"/>'
        '<line x1="12" y1="20" x2="12" y2="4"/>'
        '<line x1="6" y1="20" x2="6" y2="14"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_layers(color: str = "#2563EB", size: int = 18) -> str:
    inner = (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 12 12 17 22 12"/>'
        '<polyline points="2 17 12 22 22 17"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_compass(color: str = "#2563EB", size: int = 18) -> str:
    inner = '<circle cx="12" cy="12" r="9"/><polygon points="16 8 14 14 8 16 10 10 16 8"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_target(color: str = "#2563EB", size: int = 18) -> str:
    inner = '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_upload(color: str = "#2563EB", size: int = 18) -> str:
    inner = (
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
        '<polyline points="17 8 12 3 7 8"/>'
        '<line x1="12" y1="3" x2="12" y2="15"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_cpu(color: str = "#2563EB", size: int = 18) -> str:
    inner = (
        '<rect x="5" y="5" width="14" height="14" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6"/>'
        '<line x1="9" y1="2" x2="9" y2="5"/>'
        '<line x1="15" y1="2" x2="15" y2="5"/>'
        '<line x1="9" y1="19" x2="9" y2="22"/>'
        '<line x1="15" y1="19" x2="15" y2="22"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=1.8)


def icon_home(color: str = "#475569", size: int = 15) -> str:
    inner = (
        '<path d="M3 10.5L12 3l9 7.5"/>'
        '<path d="M5 9.5V20a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_reset(color: str = "#2563EB", size: int = 15) -> str:
    inner = (
        '<polyline points="1 4 1 10 7 10"/>'
        '<path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_logout(color: str = "#475569", size: int = 15) -> str:
    inner = (
        '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>'
        '<polyline points="16 17 21 12 16 7"/>'
        '<line x1="21" y1="12" x2="9" y2="12"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_moon(color: str = "#475569", size: int = 16) -> str:
    inner = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>'
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)


def icon_sun(color: str = "#FBBF24", size: int = 16) -> str:
    inner = (
        '<circle cx="12" cy="12" r="4"/>'
        '<line x1="12" y1="2" x2="12" y2="4"/>'
        '<line x1="12" y1="20" x2="12" y2="22"/>'
        '<line x1="4.93" y1="4.93" x2="6.34" y2="6.34"/>'
        '<line x1="17.66" y1="17.66" x2="19.07" y2="19.07"/>'
        '<line x1="2" y1="12" x2="4" y2="12"/>'
        '<line x1="20" y1="12" x2="22" y2="12"/>'
        '<line x1="6.34" y1="17.66" x2="4.93" y2="19.07"/>'
        '<line x1="19.07" y1="4.93" x2="17.66" y2="6.34"/>'
    )
    return _svg_img(inner, size, size, stroke=color, stroke_width=2.0)
