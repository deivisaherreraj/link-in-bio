import json
import logging
import os
from datetime import datetime
from typing import Any, TypeGuard

import configcatclient
import dotenv

from website_frontend.integrations.observability import log_fail_closed_event
from website_frontend.shared.schedule_types import LiveSchedule, WeekdayKey

logger = logging.getLogger(__name__)


def _is_weekday_key(value: object) -> TypeGuard[WeekdayKey]:
    return isinstance(value, str) and value in {"0", "1", "2", "3", "4", "5", "6"}


class ConfigCatAPI:
    dotenv.load_dotenv()

    CONFIGCAT_SDK_KEY = os.environ.get("CONFIGCAT_SDK_KEY")

    configcat: Any

    def __init__(self) -> None:
        # The client is created on first use so that importing a service never
        # fails because of a missing or invalid SDK key.
        self._client_initialized = False

    def _create_client(self) -> Any | None:
        if self.CONFIGCAT_SDK_KEY is None:
            return None

        try:
            return configcatclient.get(self.CONFIGCAT_SDK_KEY)
        except Exception as exc:
            log_fail_closed_event(
                logger,
                event="configcat_client_init_failed_closed",
                integration="configcat",
                operation="client_init",
                context={"error_type": type(exc).__name__},
            )
            return None

    def _get_client(self) -> Any | None:
        # Initialization runs once: an invalid SDK key does not change until the
        # process restarts, so it is not retried on every request.
        if not self._client_initialized:
            self._client_initialized = True
            if not hasattr(self, "configcat"):
                client = self._create_client()
                if client is not None:
                    self.configcat = client

        return getattr(self, "configcat", None)

    def _get_config_value(self, key: str, default: str) -> str:
        client = self._get_client()
        if client is None:
            return default

        try:
            response: Any = client.get_value(key, default)
        except Exception as exc:
            log_fail_closed_event(
                logger,
                event="configcat_get_value_failed_closed",
                integration="configcat",
                operation="get_value",
                context={"key": key, "error_type": type(exc).__name__},
            )
            return default

        if not isinstance(response, str):
            return default

        return response

    def _normalize_schedule(self, payload: object) -> LiveSchedule:
        if not isinstance(payload, dict):
            return {}

        normalized: LiveSchedule = {}

        for key, value in payload.items():
            if not _is_weekday_key(key):
                continue

            if not isinstance(value, str):
                continue

            schedule_time = value.strip()
            if not schedule_time:
                continue

            try:
                datetime.strptime(schedule_time, "%H:%M")
            except ValueError:
                continue

            normalized[key] = schedule_time

        return normalized

    def schedule(self) -> LiveSchedule:
        response = self._get_config_value("live_schedule", "")

        try:
            parsed = json.loads(response)
        except json.JSONDecodeError:
            return {}

        return self._normalize_schedule(parsed)
