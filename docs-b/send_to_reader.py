#!/usr/bin/env python3

"""
Send a PDF to your Kindle (or to yourself) via email.

SETUP (one time):
    1. Go to amazon.com/myk (Manage Your Content and Devices) > Preferences >
       Personal Document Settings.
    2. Find your Kindle's email address, which looks like whatever_XXXX@kindle.com.
    3. Under "Approved Personal Document E-mail List", add the address you will
       send from. Amazon only accepts documents from senders you have approved.
    4. Create an app password for the sending account. Your normal account
       password will not work with smtplib.
         - Yahoo: Account Security > App passwords
         - Gmail: Google Account > Security > 2-Step Verification > App passwords
           (also change SMTP_HOST below)
    5. Copy .env.example to .env and fill in your values.

USAGE:
    - pip install python-dotenv
    - python3 send_to_reader.py mybook.pdf
    - python3 docs-b/send_to_reader.py /opt/docs-b/docs-b/library/mybook.pdf
    - python3 docs-b/send_to_reader.py docs-b/library/mybook.pdf
    - python3 docs-b/send_to_reader.py docs-b/library/mybook.pdf --self  (email it to yourself, not the reader)
"""

import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

# .env from the folder you run this in (or its parents), so it works once installed
load_dotenv(find_dotenv(usecwd=True))
# then fill in anything missing from the docs-b project's own .env
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# -----------------------------------------------------------------
# SMTP_HOST = "smtp.gmail.com"
SMTP_HOST = "smtp.mail.yahoo.com"
# port 465 uses tls from the start of the connection
SMTP_PORT = 465
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
SENDER_PASSWORD = os.environ.get("SENDER_APP_PASSWORD")
READER_EMAIL = os.environ.get("READER_EMAIL")
# -----------------------------------------------------------------


def send_to_reader(pdf_path: str, convert: bool = False, to_self: bool = False):
    recipient = SENDER_EMAIL if to_self else READER_EMAIL
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(pdf_path)
    missing = [
        name
        for name, value in (
            ("SENDER_EMAIL", SENDER_EMAIL),
            ("SENDER_APP_PASSWORD", SENDER_PASSWORD),
            ("READER_EMAIL", recipient),
        )
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required settings: {', '.join(missing)}")
    msg = EmailMessage()
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient
    # Kindle only: the subject "convert" asks Amazon to turn the PDF into
    # reflowable Kindle text. With any other subject it stays a PDF.
    # TODO: compare both on a real Kindle, and remove --convert if it isn't useful
    if to_self:
        msg["Subject"] = f"PDF: {os.path.basename(pdf_path)}"
    elif convert:
        msg["Subject"] = "convert"
    else:
        msg["Subject"] = "Send to Kindle"
    with open(pdf_path, "rb") as f:
        data = f.read()
        filename = os.path.basename(pdf_path)
        msg.add_attachment(
            data,
            maintype="application",
            subtype="pdf",
            filename=filename,
        )
    with smtplib.SMTP_SSL(
        SMTP_HOST, SMTP_PORT, context=ssl.create_default_context(), timeout=60
    ) as smtp:
        smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
        smtp.send_message(msg)

    print(f"{filename} sent to {recipient}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 send_to_reader.py <path-to-pdf> [--convert | --self]")
        sys.exit(1)
    pdf_file = sys.argv[1]
    do_convert = "--convert" in sys.argv
    send_to_reader(pdf_file, convert=do_convert, to_self="--self" in sys.argv)
