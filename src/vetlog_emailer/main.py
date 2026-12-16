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

import argparse
import base64
import mimetypes
import os
from email.message import EmailMessage

from googleapiclient.errors import HttpError

from . import __project__, __version__
from .shared.config import get_settings
from .shared.gmail_client import GmailClient
from .shared.logger import Logger
from .shared.template import EmailTemplate

logger = Logger(__name__)


def build_message(language: str = "en", attachments=None):
    """Build a base64url-encoded message payload for the Gmail API."""
    settings = get_settings()
    template = EmailTemplate()
    msg = EmailMessage()
    msg["To"] = settings.EMAIL_TO
    msg["Cc"] = settings.EMAIL_CC
    msg["Subject"] = template.get_subject(language)
    msg["From"] = "me"
    msg.set_content(template.get_body(language))

    for path in attachments or []:
        ctype, encoding = mimetypes.guess_type(path)
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        with open(path, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype=maintype,
                subtype=subtype,
                filename=os.path.basename(path),
            )

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return {"raw": raw}


def send_email(language: str = "en", attachments=None):
    """Send an email and return the Gmail API response."""
    gmail_client = GmailClient()
    service = gmail_client.get_service()
    message = build_message(language=language, attachments=attachments)
    try:
        sent = service.users().messages().send(userId="me", body=message).execute()
        logger.info(f"Message sent. ID: {sent['id']}")
        return sent
    except HttpError as error:
        print(f"Gmail API error: {error}")
        raise


def send_email_cli():
    parser = argparse.ArgumentParser(description="Send an email via the Gmail API.")
    parser.add_argument(
        "--language", choices=["en", "es"], default="en", help="Template language"
    )
    parser.add_argument("--attach", nargs="*", help="File path(s) to attach")
    args = parser.parse_args()
    send_email(language=args.language, attachments=args.attach)


def version_check():
    """Print version info"""
    logger.info("%s version %s", __project__, __version__)
