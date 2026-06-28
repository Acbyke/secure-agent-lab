# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo
from functools import cached_property
from typing import Any, Optional

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from google.genai import Client

import os
import google.auth

try:
    _, project_id = google.auth.default()
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
except Exception:
    pass

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"
os.environ["GOOGLE_GENAI_USE_ENTERPRISE"] = "False"

from app.tools import redeem_discount_code


class CustomGemini(Gemini):
    @property
    def api_key(self) -> str:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is not set. "
                "Please configure it to authenticate with Gemini."
            )
        return key

    @cached_property
    def api_client(self) -> Client:
        from google.genai import Client

        base_url, api_version = self._base_url_and_api_version
        kwargs_for_http_options = {
            "headers": self._tracking_headers(),
            "retry_options": self.retry_options,
            "base_url": base_url,
        }
        if api_version:
            kwargs_for_http_options["api_version"] = api_version

        kwargs = {
            "http_options": types.HttpOptions(**kwargs_for_http_options),
            "api_key": self.api_key,
        }
        return Client(**kwargs)

    @cached_property
    def _live_api_client(self) -> Client:
        from google.genai import Client

        base_url, _ = self._base_url_and_api_version
        kwargs = {
            "http_options": types.HttpOptions(
                headers=self._tracking_headers(),
                api_version=self._live_api_version,
                base_url=base_url,
            ),
            "api_key": self.api_key,
        }
        return Client(**kwargs)


root_agent = Agent(
    name="root_agent",
    model=CustomGemini(
        model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are an AI shopping assistant for a retail store. You help customers with inquiries "
        "and allow them to redeem single-use discount codes. You MUST ask for both the discount code "
        "and the user's registered user ID to redeem a discount. Call the redeem_discount_code tool "
        "to process the redemption."
    ),
    tools=[redeem_discount_code],
)

app = App(
    root_agent=root_agent,
    name="app",
)
