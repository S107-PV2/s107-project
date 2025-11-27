echo "📤 Enviando e-mail via Mailtrap..."
pwd

python3 <<EOF
import smtplib
from email.mime.text import MIMEText
import os

EMAIL_DESTINO = os.getenv("EMAIL_DESTINO")
MAILTRAP_USER = os.getenv("USERNAME")
MAILTRAP_PASS = os.getenv("PASSWORD")

# Caminho do arquivo de cobertura
coverage_path = "coverage.txt"

# Lê a cobertura
try:
    with open(coverage_path, "r") as f:
        coverage_content = f.read()
except Exception as e:
    coverage_content = f"⚠️ Não foi possível ler o arquivo de cobertura: {e}"

# Monta a mensagem
msg_body = f"""
✅ O pipeline foi executado com sucesso!

📊 **Cobertura de Testes**
----------------------------------
{coverage_content}
"""

msg = MIMEText(msg_body)
msg["Subject"] = "Status do Jenkins - Pipeline Concluído + Cobertura"
msg["From"] = "jenkins@flagit.com"
msg["To"] = EMAIL_DESTINO

try:
    with smtplib.SMTP("sandbox.smtp.mailtrap.io", 2525) as server:
        server.login(MAILTRAP_USER, MAILTRAP_PASS)
        server.send_message(msg)
    print("✅ E-mail enviado com sucesso para:", EMAIL_DESTINO)
except Exception as e:
    print("❌ Erro ao enviar e-mail:", e)
EOF
