from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

VENV_LIB_DIR = PROJECT_ROOT / "venv" / "lib"
VENV_SITE_PACKAGES = sorted(VENV_LIB_DIR.glob("python*/site-packages"))
if VENV_SITE_PACKAGES:
	venv_site_packages_path = str(VENV_SITE_PACKAGES[0])
	if venv_site_packages_path not in sys.path:
		sys.path.insert(0, venv_site_packages_path)

import importlib
from collections.abc import Iterator

import dash.dcc as dcc
import dash.html as html


def walk_components(component) -> Iterator[object]:
    if component is None:
        return

    stack = [component]
    while stack:
        current = stack.pop()
        yield current

        children = getattr(current, "children", None)
        if children is None:
            continue
        if isinstance(children, (list, tuple)):
            stack.extend(reversed(children))
        else:
            stack.append(children)


def get_task5_app():
    task5 = importlib.import_module("task5")
    return task5.create_app()


def test_header_is_present():
    app = get_task5_app()
    headers = [
        c
        for c in walk_components(app.layout)
        if isinstance(c, html.H1) and "Soul Foods Pink Morsel Sales Visualiser" in str(c.children)
    ]
    assert headers, "Expected app header was not found in layout"


def test_visualisation_is_present():
    app = get_task5_app()
    charts = [
        c for c in walk_components(app.layout) if isinstance(c, dcc.Graph) and c.id == "sales-line-chart"
    ]
    assert charts, "Sales line chart component is missing"


def test_region_picker_is_present():
    app = get_task5_app()
    pickers = [
        c for c in walk_components(app.layout) if isinstance(c, dcc.RadioItems) and c.id == "region-filter"
    ]
    assert pickers, "Region picker radio buttons are missing"

    picker = pickers[0]
    values = {option["value"] for option in picker.options}
    assert values == {"north", "east", "south", "west", "all"}


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main(["-v", __file__]))
