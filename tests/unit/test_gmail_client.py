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

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from vetlog_emailer.shared import gmail_client


@pytest.fixture
def client_and_paths(tmp_path, monkeypatch):
    credentials_path = tmp_path / "credentials.json"
    token_path = tmp_path / "token.json"
    monkeypatch.setattr(
        gmail_client,
        "get_settings",
        lambda: SimpleNamespace(
            CREDENTIALS_PATH=str(credentials_path),
            TOKEN_PATH=str(token_path),
        ),
    )
    return gmail_client.GmailClient(), credentials_path, token_path


def test_get_service_reuses_valid_cached_credentials(client_and_paths, monkeypatch):
    client, _credentials_path, token_path = client_and_paths
    token_path.write_text("cached token", encoding="utf-8")
    credentials = Mock(valid=True)
    service = object()
    load_credentials = Mock(return_value=credentials)
    start_oauth = Mock()
    build_service = Mock(return_value=service)
    monkeypatch.setattr(
        gmail_client.Credentials, "from_authorized_user_file", load_credentials
    )
    monkeypatch.setattr(
        gmail_client.InstalledAppFlow, "from_client_secrets_file", start_oauth
    )
    monkeypatch.setattr(gmail_client, "build", build_service)

    assert client.get_service() is service

    load_credentials.assert_called_once_with(str(token_path), gmail_client.SCOPES)
    start_oauth.assert_not_called()
    credentials.to_json.assert_not_called()
    assert token_path.read_text(encoding="utf-8") == "cached token"
    build_service.assert_called_once_with("gmail", "v1", credentials=credentials)


def test_get_service_refreshes_expired_credentials_and_persists_token(
    client_and_paths, monkeypatch
):
    client, _, token_path = client_and_paths
    token_path.write_text("expired token", encoding="utf-8")
    credentials = Mock(valid=False, expired=True, refresh_token="refresh-token")
    credentials.to_json.return_value = '{"token": "refreshed"}'
    request = object()
    service = object()
    load_credentials = Mock(return_value=credentials)
    start_oauth = Mock()
    build_service = Mock(return_value=service)
    monkeypatch.setattr(
        gmail_client.Credentials, "from_authorized_user_file", load_credentials
    )
    monkeypatch.setattr(
        gmail_client.InstalledAppFlow, "from_client_secrets_file", start_oauth
    )
    monkeypatch.setattr(gmail_client, "Request", Mock(return_value=request))
    monkeypatch.setattr(gmail_client, "build", build_service)

    assert client.get_service() is service

    credentials.refresh.assert_called_once_with(request)
    start_oauth.assert_not_called()
    assert token_path.read_text(encoding="utf-8") == '{"token": "refreshed"}'
    build_service.assert_called_once_with("gmail", "v1", credentials=credentials)


def test_get_service_runs_oauth_when_no_token_exists(client_and_paths, monkeypatch):
    client, credentials_path, token_path = client_and_paths
    credentials = Mock(valid=True)
    credentials.to_json.return_value = '{"token": "new"}'
    flow = Mock()
    flow.run_local_server.return_value = credentials
    start_oauth = Mock(return_value=flow)
    build_service = Mock(return_value=object())
    monkeypatch.setattr(
        gmail_client.InstalledAppFlow, "from_client_secrets_file", start_oauth
    )
    monkeypatch.setattr(gmail_client, "build", build_service)

    client.get_service()

    start_oauth.assert_called_once_with(str(credentials_path), gmail_client.SCOPES)
    flow.run_local_server.assert_called_once_with(port=0)
    assert token_path.read_text(encoding="utf-8") == '{"token": "new"}'
    build_service.assert_called_once_with("gmail", "v1", credentials=credentials)


def test_get_service_runs_oauth_for_invalid_credentials_without_refresh_token(
    client_and_paths, monkeypatch
):
    client, credentials_path, token_path = client_and_paths
    token_path.write_text("invalid token", encoding="utf-8")
    credentials = Mock(valid=False, expired=True, refresh_token=None)
    new_credentials = Mock(valid=True)
    new_credentials.to_json.return_value = '{"token": "replacement"}'
    flow = Mock()
    flow.run_local_server.return_value = new_credentials
    load_credentials = Mock(return_value=credentials)
    start_oauth = Mock(return_value=flow)
    monkeypatch.setattr(
        gmail_client.Credentials, "from_authorized_user_file", load_credentials
    )
    monkeypatch.setattr(
        gmail_client.InstalledAppFlow, "from_client_secrets_file", start_oauth
    )
    monkeypatch.setattr(gmail_client, "build", Mock(return_value=object()))

    client.get_service()

    start_oauth.assert_called_once_with(str(credentials_path), gmail_client.SCOPES)
    flow.run_local_server.assert_called_once_with(port=0)
    credentials.refresh.assert_not_called()
    assert token_path.read_text(encoding="utf-8") == '{"token": "replacement"}'
