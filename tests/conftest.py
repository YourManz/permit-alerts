import os
import tempfile

import pytest

from permit_alerts.db import run_migrations


@pytest.fixture(autouse=True)
def tmp_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(db_file))
    run_migrations()
    yield db_file


@pytest.fixture
def mock_resend(monkeypatch):
    sent = []

    def fake_send(to_email, subject, html_body):
        sent.append({"to": to_email, "subject": subject, "html": html_body})
        return "fake-message-id"

    monkeypatch.setattr("permit_alerts.mailer.send_digest", fake_send)
    return sent
