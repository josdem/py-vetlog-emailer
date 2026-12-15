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
#  limitations under the License.

import base64
import sys
from email import policy
from email.parser import BytesParser
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from googleapiclient.errors import HttpError
from httplib2 import Response

from vetlog_emailer import main
from vetlog_emailer.shared import template


@pytest.fixture
def settings(monkeypatch):
    value = SimpleNamespace(
        EMAIL_TO="recipient@example.test",
        EMAIL_CC="copy@example.test",
        EMAIL_SUBJECT="Stock report",
        DOCTOR_INFO="Dear Doctor,",
        DOCTOR_INFO_ES="Estimado Médico,",
    )
    monkeypatch.setattr(main, "get_settings", lambda: value)
    monkeypatch.setattr(template, "get_settings", lambda: value)
    return value


def decode(payload):
    assert set(payload) == {"raw"}
    return BytesParser(policy=policy.default).parsebytes(
        base64.urlsafe_b64decode(payload["raw"])
    )


def test_build_plain_message(settings):
    message = decode(main.build_message("Relatório de estoque"))
    assert message["To"] == settings.EMAIL_TO
    assert message["Cc"] == settings.EMAIL_CC
    assert message["Subject"] == settings.EMAIL_SUBJECT
    assert str(message["From"]) == "me"
    assert message.get_body().get_content().strip() == "Relatório de estoque"
    assert list(message.iter_attachments()) == []


def test_build_message_with_attachments(settings, tmp_path):
    report = tmp_path / "report.txt"
    report.write_bytes(b"stock=42")
    opaque = tmp_path / "data.unknown_extension_for_test"
    opaque.write_bytes(b"\x00\xff\x01")
    message = decode(main.build_message("body", attachments=[report, opaque]))
    attachments = list(message.iter_attachments())
    assert [part.get_filename() for part in attachments] == [report.name, opaque.name]
    assert [part.get_content_type() for part in attachments] == [
        "text/plain",
        "application/octet-stream",
    ]
    assert [part.get_payload(decode=True) for part in attachments] == [
        report.read_bytes(),
        opaque.read_bytes(),
    ]
    assert message.get_body().get_content().strip() == "body"


@pytest.fixture
def gmail(monkeypatch):
    factory = MagicMock()
    monkeypatch.setattr(main, "GmailClient", factory)
    send = factory.return_value.get_service.return_value.users.return_value.messages.return_value.send
    return factory, send


def test_send_email_uses_encoded_payload(settings, gmail, capsys):
    factory, send = gmail
    send.return_value.execute.return_value = {"id": "message-test"}
    assert main.send_email("test") == {"id": "message-test"}
    factory.assert_called_once_with()
    send.assert_called_once()
    kwargs = send.call_args.kwargs
    assert kwargs["userId"] == "me"
    assert decode(kwargs["body"]).get_body().get_content().strip() == "test"
    send.return_value.execute.assert_called_once_with()
    assert "Message sent. ID: message-test" in capsys.readouterr().out


def test_send_email_propagates_http_error(settings, gmail, capsys):
    _, send = gmail
    error = HttpError(Response({"status": "403"}), b'{"error":{"message":"Forbidden"}}')
    send.return_value.execute.side_effect = error
    with pytest.raises(HttpError) as exc:
        main.send_email("test")
    assert exc.value is error
    assert "Gmail API error:" in capsys.readouterr().out


@pytest.mark.parametrize("attachments", [[], ["a.txt", "b.pdf"]])
def test_cli_forwards_body_and_attachments(monkeypatch, attachments):
    args = ["send", "--body", "test"]
    if attachments:
        args.extend(["--attach", *attachments])
    monkeypatch.setattr(sys, "argv", args)
    send = MagicMock()
    monkeypatch.setattr(main, "send_email", send)
    main.send_email_cli()
    send.assert_called_once_with("test", attachments=attachments or None)


def test_cli_requires_body(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["send"])
    send = MagicMock()
    monkeypatch.setattr(main, "send_email", send)
    with pytest.raises(SystemExit) as exc:
        main.send_email_cli()
    assert exc.value.code == 2
    send.assert_not_called()


def test_version_check(monkeypatch):
    logger = MagicMock()
    monkeypatch.setattr(main, "logger", logger)
    main.version_check()
    logger.info.assert_called_once_with(
        "%s version %s", main.__project__, main.__version__
    )


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        (
            "en",
            (
                "Dear Doctor,\n\n"
                "Please notice the vaccines stock file as attachment and use those "
                "quantities in case we need to buy vaccines in this month.\n\n"
                "Let me know if any questions.\nThank you!\nhttps://vetlog.org/"
            ),
        ),
        (
            "es",
            (
                "Estimado Médico,\n\n"
                "Favor de considerar las cantidades del archivo adjunto para cualquier "
                "pedido de vacunas que se necesite durante el mes.\n\n"
                "Déjanos saber si tienes alguna duda.\n¡Gracias!\nhttps://vetlog.org/"
            ),
        ),
    ],
)
def test_cli_vaccine_stock_template(
    language, expected, settings, gmail, tmp_path, monkeypatch
):
    _, send = gmail
    send.return_value.execute.return_value = {"id": "message-test"}
    report = tmp_path / "stock.csv"
    report.write_bytes(b"vaccine,quantity\nexample,12\n")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "send",
            "--template",
            "vaccine-stock",
            "--language",
            language,
            "--attach",
            str(report),
        ],
    )
    main.send_email_cli()
    send.assert_called_once()
    message = decode(send.call_args.kwargs["body"])
    assert message.get_body().get_content().rstrip("\r\n") == expected
    parts = list(message.iter_attachments())
    assert len(parts) == 1
    assert parts[0].get_filename() == report.name
    assert parts[0].get_payload(decode=True) == report.read_bytes()


@pytest.mark.parametrize(
    "args",
    [
        ["--template", "vaccine-stock"],
        ["--template", "vaccine-stock", "--language", "en"],
        ["--template", "vaccine-stock", "--language", "fr", "--attach", "stock.csv"],
        ["--template", "unknown", "--language", "en", "--attach", "stock.csv"],
        [
            "--body",
            "custom",
            "--template",
            "vaccine-stock",
            "--language",
            "en",
            "--attach",
            "stock.csv",
        ],
        ["--body", "custom", "--language", "es"],
    ],
)
def test_cli_rejects_invalid_template_options(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["send", *args])
    send = MagicMock()
    monkeypatch.setattr(main, "send_email", send)
    with pytest.raises(SystemExit) as exc:
        main.send_email_cli()
    assert exc.value.code == 2
    send.assert_not_called()
