# Copyright (c) 2021-2026 Splunk Inc.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0

from pathlib import Path

import pytest
from soar_sdk.action_results import PermissiveActionOutput
from soar_sdk.views.template_renderer import JinjaTemplateRenderer

from src.views import view_context


ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize(
    "template,headers",
    [
        ("googlepeople_copy_contact.html", ["Resource Name", "Email", "Phone Number", "Contact Group Resource Name"]),
        ("googlepeople_list_directory.html", ["Resource Name", "Email"]),
    ],
)
def test_custom_views_headers_and_escaping(template, headers):
    renderer = JinjaTemplateRenderer(str(ROOT / "templates"))
    person = PermissiveActionOutput(
        resourceName="people/123",
        emailAddresses=[{"value": "o'hara@example.com", "metadata": {"source": {"type": "CONTACT"}}}],
        names=[{"displayName": "<script>alert(1)</script>"}],
    )
    html = renderer.render_template(template, {**view_context([person]), "container": 12})
    positions = [html.index(f"<th>{header}</th>") for header in headers]
    assert positions == sorted(positions)
    assert 'class="googlepeople"' in html
    assert "people/123" in html
    assert "o&#39;hara@example.com" in html
    assert "<script>alert(1)</script>" not in html
    assert "\\u0027" in html
    assert "0, 12, null, false" in html


@pytest.mark.parametrize("template", ["googlepeople_copy_contact.html", "googlepeople_list_directory.html"])
def test_empty_custom_views(template):
    renderer = JinjaTemplateRenderer(str(ROOT / "templates"))
    html = renderer.render_template(template, {**view_context([]), "container": 12})
    assert "No data found" in html


@pytest.mark.parametrize("template", ["googlepeople_copy_contact.html", "googlepeople_list_directory.html"])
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
def test_custom_views_tolerate_missing_and_null_values(template, payload):
    renderer = JinjaTemplateRenderer(str(ROOT / "templates"))
    html = renderer.render_template(template, {**view_context([PermissiveActionOutput(**payload)]), "container": 12})
    assert 'class="googlepeople"' in html
    assert "<th>Resource Name</th>" in html
