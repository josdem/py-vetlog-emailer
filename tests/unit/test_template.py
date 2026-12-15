from types import SimpleNamespace

import pytest

from vetlog_emailer.shared import template


@pytest.fixture
def settings(monkeypatch):
    value = SimpleNamespace(
        DOCTOR_INFO="Dear Doctor,",
        DOCTOR_INFO_ES="Estimado Médico,",
    )
    monkeypatch.setattr(template, "get_settings", lambda: value)
    return value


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
def test_get_body_returns_expected_body(language, expected, settings):
    assert template.EmailTemplate().get_body(language) == expected


def test_get_body_defaults_to_spanish(settings):
    assert template.EmailTemplate().get_body().startswith("Estimado Médico,\n\n")


def test_get_body_english(settings):
    body = template.EmailTemplate().get_body("en")
    assert body.startswith("Dear Doctor,\n\n")


def test_get_body_injects_configured_doctor_info(monkeypatch):
    monkeypatch.setattr(
        template,
        "get_settings",
        lambda: SimpleNamespace(
            DOCTOR_INFO="Hello vet",
            DOCTOR_INFO_ES="Hola vet",
        ),
    )
    email_template = template.EmailTemplate()
    assert email_template.get_body("en").startswith("Hello vet\n\n")
    assert email_template.get_body("es").startswith("Hola vet\n\n")


def test_get_subject_returns_expected_subjects(monkeypatch):
    monkeypatch.setattr(
        template,
        "get_settings",
        lambda: SimpleNamespace(
            DOCTOR_INFO="Hello vet",
            DOCTOR_INFO_ES="Hola vet",
        ),
    )
    email_template = template.EmailTemplate()
    assert email_template.get_subject("en") == "Vaccine Stock Update"
    assert email_template.get_subject("es") == "Actualización de Existencias de Vacunas"
