import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import ui


@pytest.mark.parametrize("url", ["http://localhost:8501/", "http://127.0.0.1:8501"])
def test_local_page_keeps_the_privacy_promise(url):
    assert ui.is_local(url)
    assert "Files stay on this computer" in ui.stats(ui.is_local(url))


@pytest.mark.parametrize("url", ["https://sheettidy.streamlit.app/", "http://192.168.1.5:8501",
                                 "https://localhost.example.com", None])
def test_other_addresses_make_no_privacy_promise(url):
    page = ui.nav(ui.is_local(url)) + ui.stats(ui.is_local(url))
    assert "on this computer" not in page and "on your computer" not in page
    assert "Online demo" in page
