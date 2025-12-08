import os
import smtplib
from email.mime.text import MIMEText

# Variáveis de ambiente
email_destino = os.getenv("EMAIL_DESTINO")
smtp_user = os.getenv("USERNAME")
smtp_pass = os.getenv("PASSWORD")

if not email_destino:
    raise ValueError("Variável de ambiente EMAIL_DESTINO não definida.")

if not smtp_user or not smtp_pass:
    raise ValueError("Credenciais SMTP não definidas.")

# Configuração do e-mail
msg = MIMEText("O pipeline foi executado com sucesso!")
msg["Subject"] = "Status do Jenkins - Pipeline Concluído"
msg["From"] = "jenkins@flagit.com"
msg["To"] = email_destino

try:
    # Enviar e-mail via Mailtrap
    with smtplib.SMTP("sandbox.smtp.mailtrap.io", 2525) as server:
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    print(f"[OK] E-mail enviado com sucesso para: {email_destino}")
except Exception as e:
    print(f"[ERRO] Erro ao enviar e-mail: {e}")
    raise