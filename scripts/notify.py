import os
import smtplib
from email.mime.text import MIMEText

# Variável de ambiente para o e-mail
email = os.getenv("EMAIL")

if not email:
    raise ValueError("Variável de ambiente EMAIL não definida.")

# Configuração do e-mail
msg = MIMEText("Pipeline executado com sucesso!")
msg["Subject"] = "Notificação do Pipeline"
msg["From"] = email
msg["To"] = email

# Enviar e-mail
with smtplib.SMTP("smtp.gmail.com", 587) as server:
    server.starttls()
    server.login(email, os.getenv("EMAIL_PASSWORD"))
    server.sendmail(email, [email], msg.as_string())

print("Notificação enviada com sucesso!")