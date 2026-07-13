import smtplib
import threading

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_email(sender, password, receiver, subject, body):

    msg = MIMEMultipart()

    msg["From"] = sender
    msg["To"] = receiver
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)

    server.send_message(msg)

    server.quit()


def send_email_async(sender, password, receiver, subject, body):

    threading.Thread(
        target=send_email,
        args=(
            sender,
            password,
            receiver,
            subject,
            body,
        ),
        daemon=True,
    ).start()