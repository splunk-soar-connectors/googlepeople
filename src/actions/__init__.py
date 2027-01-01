# This source file is __init__.py.
#
# Copyright (c) 2021-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
from soar_sdk.app import App

from ..views import render_copy_contact, render_list_directory
from .copy_contact import CopyContactSummary, copy_contact
from .get_user_profile import GetUserProfileSummary, get_user_profile
from .list_directory import ListDirectorySummary, list_directory
from .list_other_contacts import ListOtherContactsSummary, list_other_contacts
from .list_people import ListPeopleSummary, list_people
from .make_request import make_request


def register_actions(app: App) -> None:
    app.register_action(
        copy_contact,
        name="copy contact",
        identifier="copy_contact",
        description="Copy 'Other contact' to 'myContacts' group",
        action_type="generic",
        read_only=False,
        summary_type=CopyContactSummary,
        view_handler=render_copy_contact,
        view_template="googlepeople_copy_contact.html",
    )
    app.register_action(
        get_user_profile,
        name="get user profile",
        identifier="get_user_profile",
        description="Provides information about a person given account ID",
        action_type="investigate",
        read_only=True,
        summary_type=GetUserProfileSummary,
        render_as="table",
    )
    app.register_action(
        list_directory,
        name="list directory",
        identifier="list_directory",
        description="Lists all contacts and profiles in the user's domain directory",
        action_type="investigate",
        read_only=True,
        summary_type=ListDirectorySummary,
        view_handler=render_list_directory,
        view_template="googlepeople_list_directory.html",
    )
    app.register_action(
        list_other_contacts,
        name="list other contacts",
        identifier="list_other_contacts",
        description="Lists all contacts that are not in a contact group",
        action_type="investigate",
        read_only=True,
        summary_type=ListOtherContactsSummary,
        verbose='This action lists all "Other contacts" which are contacts that are not in another contact group. These contacts are typically automatically created from interactions.',
        render_as="table",
    )
    app.register_action(
        list_people,
        name="list people",
        identifier="list_people",
        description="Lists authenticated user's contacts",
        action_type="investigate",
        read_only=True,
        summary_type=ListPeopleSummary,
        render_as="table",
    )
    app.make_request()(make_request)
