"""The web app must keep each visitor's data to themselves."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

import smart_ai_file_organizer
from smart_ai_file_organizer.config import EXAMPLE_CONFIG

APP = Path(smart_ai_file_organizer.__file__).with_name("streamlit_app.py")
TEXT = "zebra giraffe elephant enclosure keeper feeding"


def open_page(name, **state):
    app = AppTest.from_file(str(APP), default_timeout=60)
    for key, value in state.items():
        app.session_state[key] = value
    app.run()
    app.radio[0].set_value(name).run()
    assert not app.exception
    return app


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception
    return app


def classify_text(app, text=TEXT):
    app.text_area[0].set_value(text).run()
    click(app, "Classify")
    return app.metric[0].value


def test_correction_stays_with_the_visitor_who_made_it():
    saved = EXAMPLE_CONFIG.read_bytes()
    first, second = open_page("Try with Text"), open_page("Try with Text")
    assert "Legal" not in classify_text(first)

    first.selectbox[0].set_value("Legal").run()
    click(first, "Apply Override")

    assert "Legal" in classify_text(first)
    assert "Legal" not in classify_text(second)
    assert EXAMPLE_CONFIG.read_bytes() == saved


def test_document_text_is_escaped():
    row = {
        "filename": "a.txt", "new_name": "a.txt", "category": "Other", "confidence": 20.0,
        "is_low": True, "language": "English", "words": 1,
        "preview": "<img src=x onerror=alert(1)>", "overridden": False,
    }
    app = open_page("Results & Export", results=[row])
    assert not any("<img" in m.value for m in app.markdown)


def test_sample_files_are_sorted():
    app = click(open_page("Classify Files"), "No files handy? Try 4 sample files")
    assert [r["category"] for r in app.session_state["results"]] == ["Finance", "Resume", "Medical", "Legal"]


def test_correction_and_clear_reach_the_classify_page():
    app = click(open_page("Classify Files"), "No files handy? Try 4 sample files")
    app.radio[0].set_value("Results & Export").run()
    app.selectbox[0].set_value("Research").run()
    click(app, "Apply")
    # The Classify page draws its table from last_batch.
    first = app.session_state["last_batch"][0]
    assert (first["category"], first["is_low"]) == ("Research", False)

    click(app, "Clear All Results")
    assert "last_batch" not in app.session_state


def test_new_category_is_used():
    app = open_page("Category Manager")
    app.text_input[0].set_value("Zoo").run()
    app.text_area[-1].set_value(TEXT).run()
    click(app, "Add Category")
    app.radio[0].set_value("Try with Text").run()
    assert "Zoo" in classify_text(app)
