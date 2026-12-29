# Copyright (c) 2021-2026 Splunk Inc.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0

import re

import pytest
from soar_sdk.action_results import ActionResult

from src.app import app


def render_view(action, *results):
    context = {
        "QS": {},
        "container": 12,
        "app": 1,
        "no_connection": False,
        "google_maps_key": False,
    }
    runs = [
        ({"total_objects": len(results), "total_objects_successful": len(results)}, list(results))
    ]
    html = app.get_actions()[action].meta.view_handler(action, runs, context)
    assert context["prerender"]
    assert html.lstrip().startswith("<div")
    return html


@pytest.mark.parametrize(
    "action,headers",
    [
        ("copy_contact", ["Resource Name", "Email", "Phone Number", "Contact Group Resource Name"]),
        ("list_directory", ["Resource Name", "Email"]),
    ],
)
def test_custom_views_headers_and_escaping(action, headers):
    result = ActionResult(True, "")
    result.add_data(
        {
            "resourceName": "people/123",
            "emailAddresses": [
                {"value": "o'hara@example.com", "metadata": {"source": {"type": "CONTACT"}}},
                {"value": "profile@example.com", "metadata": {"source": {"type": "PROFILE"}}},
            ],
        }
    )
    other_result = ActionResult(True, "")
    other_result.add_data({"resourceName": "people/<script>alert(1)</script>"})
    html = render_view(action, result, other_result)
    positions = [html.index(f"<th>{header}</th>") for header in headers]
    assert positions == sorted(positions)
    assert 'class="googlepeople"' in html
    assert "people/123" in html
    assert "o&#39;hara@example.com" in html
    assert ("profile@example.com" in html) == (action == "list_directory")
    assert "<script>alert(1)</script>" not in html
    assert "people/&lt;script&gt;" in html
    assert "\\u0027" in html
    assert "0, 12, null, false" in html
    table_id = re.search(r'id="(googlepeople-results-[^"]+)"', html).group(1)
    assert f'document.getElementById("{table_id}")' in html
    assert "paging: false" in html


@pytest.mark.parametrize("action", ["copy_contact", "list_directory"])
def test_empty_custom_views(action):
    html = render_view(action, ActionResult(True, ""))
    assert "No data found" in html
    assert "googlepeople-results-" not in html


@pytest.mark.parametrize("action", ["copy_contact", "list_directory"])
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"resourceName": None, "emailAddresses": None, "memberships": None},
        {"emailAddresses": [{}]},
        {"emailAddresses": [{"value": "sample@example.com", "metadata": {}}]},
        {"emailAddresses": [{"metadata": {"source": {"type": "CONTACT"}}}]},
    ],
)
def test_custom_views_tolerate_missing_and_null_values(action, payload):
    result = ActionResult(True, "")
    result.add_data(payload)
    html = render_view(action, result)
    assert 'class="googlepeople"' in html
    assert "<th>Resource Name</th>" in html
