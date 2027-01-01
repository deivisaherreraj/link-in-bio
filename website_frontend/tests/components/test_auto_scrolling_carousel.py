import reflex as rx

from website_frontend.components.ui.auto_scrolling_carousel import (
    auto_scrolling_carousel,
)
from website_frontend.state.page_state import PageState


def test_carousel_marks_only_the_loop_copy_as_clone() -> None:
    component = auto_scrolling_carousel(
        reactive_list=PageState.featured_info,
        render_function=lambda featured: rx.text(featured.title),
    )

    rendered = str(component)

    assert rendered.count("scroller-clone") == 1
    assert "animate-scroll" in rendered
    assert "scroller" in rendered
