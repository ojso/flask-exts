import smtplib
import ssl
from email.message import EmailMessage
from email.utils import getaddresses

from .sender import Sender

_SMTP_ERRORS = (
    smtplib.SMTPException,
    OSError,
)


class SmtpError(Exception):
    """Raised when sending an email via SMTP fails."""


class SmtpSSL(Sender):
    def __init__(self, host, port, user, password, timeout=10):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.timeout = timeout
        self.ssl_context = ssl.create_default_context()

    def create_emsg(self, data):
        emsg = EmailMessage()
        emsg["Subject"] = data["subject"]
        emsg.set_content(data["content"])

        emsg["From"] = data.get("From") or self.user

        emsg["To"] = data["to"]

        if "cc" in data:
            emsg["Cc"] = data["cc"]

        if "bcc" in data:
            emsg["Bcc"] = data["bcc"]

        return emsg

    def send(self, data):
        emsg = self.create_emsg(data)
        # Collect every recipient (including Bcc) before stripping the Bcc
        # header, so Bcc addresses are delivered but not disclosed to others.
        headers = (
            emsg.get_all("To", []) + emsg.get_all("Cc", []) + emsg.get_all("Bcc", [])
        )
        to_addrs = [addr for _, addr in getaddresses(headers) if addr]
        if "Bcc" in emsg:
            del emsg["Bcc"]
        try:
            with smtplib.SMTP_SSL(
                self.host,
                self.port,
                timeout=self.timeout,
                context=self.ssl_context,
            ) as smtp:
                # smtp.set_debuglevel(1)
                smtp.login(self.user, self.password)
                senderrs = smtp.send_message(emsg, to_addrs=to_addrs)
                return senderrs
        except _SMTP_ERRORS as e:
            raise SmtpError(f"send mail to {data.get('to')!r} failed") from e
