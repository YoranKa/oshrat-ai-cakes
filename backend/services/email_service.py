"""Customer notification emails via SendGrid, with a log-only local fallback."""
import logging

from config import Config

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, html: str) -> bool:
    if not Config.EMAIL_API_KEY:
        logger.info("EMAIL_API_KEY not set — email to %s skipped. Subject: %s", to_email, subject)
        return False
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail

        mail = Mail(
            from_email=Config.EMAIL_FROM,
            to_emails=to_email,
            subject=subject,
            html_content=html,
        )
        SendGridAPIClient(Config.EMAIL_API_KEY).send(mail)
        return True
    except Exception:
        logger.exception("Failed to send email to %s", to_email)
        return False


def send_approval_email(order: dict, image_url: str | None) -> bool:
    image_block = f'<p><img src="{image_url}" alt="Cake" style="max-width:400px;border-radius:12px"/></p>' if image_url else ""
    html = f"""
    <div dir="rtl" style="font-family: Arial, sans-serif; color: #333;">
      <h2>ההזמנה שלך אושרה! 🎂</h2>
      <p>שלום {order.get('customer_name', '')},</p>
      <p>אושרת אישרה את הזמנת העוגה שלך.</p>
      <p><b>מספר הזמנה:</b> {order.get('id', '')}</p>
      <p><b>תאריך:</b> {order.get('requested_date', '')}</p>
      <p><b>מחיר:</b> ₪{order.get('final_price', '')}</p>
      {image_block}
      <p>נתראה בקרוב,<br/>אושרת קונדיטוריה</p>
    </div>
    """
    return send_email(order["customer_email"], "ההזמנה שלך אושרה — אושרת קונדיטוריה", html)


def send_rejection_email(order: dict, reason: str | None) -> bool:
    reason_block = f"<p><b>סיבה:</b> {reason}</p>" if reason else ""
    html = f"""
    <div dir="rtl" style="font-family: Arial, sans-serif; color: #333;">
      <h2>עדכון לגבי ההזמנה שלך</h2>
      <p>שלום {order.get('customer_name', '')},</p>
      <p>לצערנו לא ניתן לאשר את ההזמנה שלך כרגע.</p>
      {reason_block}
      <p>מוזמנים ליצור קשר או לנסות עיצוב חדש.</p>
      <p>אושרת קונדיטוריה</p>
    </div>
    """
    return send_email(order["customer_email"], "עדכון לגבי ההזמנה — אושרת קונדיטוריה", html)
