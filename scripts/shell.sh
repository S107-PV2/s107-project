pip install pytest-cov

COVERAGE=$(pytest --cov=. --cov-report=term-missing | grep "TOTAL" | awk '{print $NF}')
export COVERAGE=$COVERAGE

python3 <<EOF
import smtplib
from email.mime.text import MIMEText
import os

EMAIL_DESTINO = os.getenv("EMAIL_DESTINO")
USER = os.getenv("USERNAME")
PASS = os.getenv("PASSWORD")
COV = os.getenv("COVERAGE")

msg = MIMEText(f"📊 Cobertura de testes: {COV}")
msg["Subject"] = "Status Jenkins - Cobertura"
msg["From"] = "jenkins@flagit.com"
msg["To"] = EMAIL_DESTINO

with smtplib.SMTP("sandbox.smtp.mailtrap.io", 2525) as server:
    server.login(USER, PASS)
    server.send_message(msg)

print("Email enviado!")
EOF
