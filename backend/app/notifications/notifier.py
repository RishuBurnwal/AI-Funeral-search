import smtplib
from datetime import UTC, datetime
from email.message import EmailMessage

from app.config import get_settings
from app.db.models import Order, OrderStatus


def utcnow_iso() -> str:
    return datetime.now(UTC).isoformat()


class OperatorNotifier:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.log_path = self.settings.resolve_path(self.settings.notification_log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def notify_status_change(
        self,
        order: Order,
        status: OrderStatus,
        funeral_data: dict | None,
    ) -> None:
        subject = f"[Funeral AI] Order {order.id} -> {status.value}"
        body = self._build_message(order=order, status=status, funeral_data=funeral_data)

        if self.settings.smtp_host:
            self._send_email(subject=subject, body=body)
            return

        self._write_log(subject=subject, body=body)

    def _build_message(self, order: Order, status: OrderStatus, funeral_data: dict | None) -> str:
        data = funeral_data or {}
        lines = [
            f"Time: {utcnow_iso()} UTC",
            f"Order ID: {order.id}",
            f"Status: {status.value}",
            f"Name: {order.first_name} {order.last_name}",
            f"Location: {order.city}, {order.state}",
            f"Location Type: {order.location_type.value}",
            "",
            "Funeral Data:",
            f"Source: {data.get('source_link', 'n/a')}",
            f"Viewing/Visitation: {data.get('viewing_visitation', 'n/a')}",
            f"Funeral/Memorial: {data.get('funeral_memorial_service', 'n/a')}",
            f"Graveside/Burial: {data.get('graveside_burial', 'n/a')}",
            f"Funeral Home: {data.get('funeral_home_name', 'n/a')}",
            f"Address: {data.get('address', 'n/a')}",
            f"Date/Time: {data.get('date_time', 'n/a')}",
            f"Notes: {data.get('notes', 'n/a')}",
        ]
        return "\n".join(lines)

    def _send_email(self, subject: str, body: str) -> None:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.settings.smtp_from
        message["To"] = self.settings.operator_email
        message.set_content(body)

        with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port) as smtp:
            if self.settings.smtp_use_tls:
                smtp.starttls()
            if self.settings.smtp_username and self.settings.smtp_password:
                smtp.login(self.settings.smtp_username, self.settings.smtp_password)
            smtp.send_message(message)

    def _write_log(self, subject: str, body: str) -> None:
        payload = f"{subject}\n{body}\n{'-' * 80}\n"
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(payload)
