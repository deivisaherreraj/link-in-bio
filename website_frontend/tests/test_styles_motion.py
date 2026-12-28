import re
from pathlib import Path

STYLES = Path(__file__).resolve().parents[1] / "assets" / "css" / "styles.css"


def _styles() -> str:
    return STYLES.read_text(encoding="utf-8")


def _reduced_motion_block(css: str) -> str:
    match = re.search(
        r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{(?P<body>.*?)\n\}",
        css,
        re.DOTALL,
    )
    assert match is not None, "styles.css must honor prefers-reduced-motion"
    return match.group("body")


def test_scroll_keyframes_and_carousel_class_are_defined_once() -> None:
    css = _styles()

    assert len(re.findall(r"@keyframes\s+scroll\b", css)) == 1
    assert len(re.findall(r"^\.animate-scroll\s*\{", css, re.MULTILINE)) == 1


def test_scroll_keyframes_keep_the_effective_loop_offset() -> None:
    css = _styles()

    assert "translateX(calc(-100% - 1rem))" in css
    assert "translateX(-50%)" not in css


def test_reduced_motion_stops_every_infinite_animation() -> None:
    css = _styles()
    block = _reduced_motion_block(css)
    infinite_selectors = re.findall(
        r"^([^\n{}@]+?)\s*\{[^{}]*?\binfinite\b[^{}]*\}", css, re.MULTILINE
    )

    assert infinite_selectors, "expected infinite animations to guard"
    for selector in infinite_selectors:
        assert selector.strip() in block, f"{selector.strip()} keeps moving"
    assert "animation: none" in block


def test_reduced_motion_keeps_every_carousel_item_reachable() -> None:
    block = _reduced_motion_block(_styles())

    assert "flex-wrap: wrap" in block
    assert "transform: none" in block
