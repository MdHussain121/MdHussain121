"""Shared design tokens for the profile SVG assets (Ember palette)."""

THEMES = {
    "dark": dict(
        bg="#0D1117",
        card="#161B22", card2="#1F262E", border="#30363D",
        text="#E6EDF3", muted="#8B949E",
        e1="#FF6B35", e2="#FFC145",
        ramp=["#161B22", "#5C2A12", "#A8421A", "#FF6B35", "#FFC145"],
        sq_a=0.16, sq_b=0.05,
    ),
    "light": dict(
        bg="#FFFFFF",
        card="#F6F8FA", card2="#EAEEF2", border="#D0D7DE",
        text="#1F2328", muted="#57606A",
        e1="#E8590C", e2="#B45309",
        ramp=["#EBEDF0", "#FFE0CC", "#FFB48A", "#F26A1B", "#B93C06"],
        sq_a=0.20, sq_b=0.07,
    ),
}

FONT_SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif'
FONT_MONO = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace'
FONT_JP = '"Hiragino Sans","Yu Gothic","Noto Sans JP","Meiryo",sans-serif'

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def wrap(w, h, body, css, title, desc):
    """Wrap SVG body in a root element with accessible title/description."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
        f"<style>{css}{REDUCED_MOTION}</style>{body}</svg>"
    )
