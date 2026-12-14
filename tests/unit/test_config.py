#  Copyright 2026 Jose Morales contact@josdem.io
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License

import os
from unittest.mock import patch

import pytest
from pydantic import ValidationError

from vetlog_emailer.shared.config import Settings


@pytest.fixture
def mock_env_vars():
    with patch.dict(
        os.environ,
        {
            "CREDENTIALS_PATH": "/tmp/credentials.json",
            "TOKEN_PATH": "/tmp/token.json",
            "EMAIL_TO": "to@email.com",
            "EMAIL_CC": "cc@email.com",
            "EMAIL_SUBJECT": "Vaccines Stock",
            "DOCTOR_INFO_EN": "Dear Doctor,",
            "DOCTOR_INFO_ES": "Estimado Médico,"
        },
    ):
        yield


def test_settings_loads_from_env(mock_env_vars):
    settings = Settings()
    assert settings.CREDENTIALS_PATH == "/tmp/credentials.json"
    assert settings.TOKEN_PATH == "/tmp/token.json"
    assert settings.EMAIL_TO == "to@email.com"
    assert settings.EMAIL_CC == "cc@email.com"
    assert settings.EMAIL_SUBJECT == "Vaccines Stock"
    assert settings.DOCTOR_INFO_ES == "Estimado Médico,"
    assert settings.DOCTOR_INFO_EN == "Dear Doctor,"


@pytest.fixture
def clean_env():
    with patch.dict(os.environ, {}, clear=True):
        yield


def test_settings_missing_required_vars(clean_env):
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
