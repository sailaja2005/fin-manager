import smtplib
from email.mime.text import MIMEText
import streamlit as st

def send_email(subject, body, to_emails):
    smtp_server = st.secrets.get("SMTP_SERVER")
    smtp_port = int(st.secrets.get("SMTP_PORT", 587))
    username = st.secrets.get("SMTP_USERNAME")
    password = st.secrets.get("SMTP_PASSWORD")
    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = ", ".join(to_emails)
    s = smtplib.SMTP(smtp_server, smtp_port)
    s.starttls()
    s.login(username, password)
    s.sendmail(username, to_emails, msg.as_string())
    s.quit()
    return True
