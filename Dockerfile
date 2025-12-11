FROM python:3.11-slim AS web

# Define o diretório de trabalho
WORKDIR /app

# Copia o arquivo de dependências
COPY requirements.txt .

# Instala as dependências
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copia os arquivos necessários
COPY ./app /app

# Expõe a porta padrão do FastAPI/Uvicorn
EXPOSE 8000

# Comando padrão para iniciar o servidor
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM jenkins/jenkins:lts AS jenkins

# Mudar para root para instalar pacotes do sistema
USER root

# Instalar Python 3, pip, venv e outras dependências
RUN apt-get update && \
    apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Criar link simbólico para python3 como python
RUN ln -sf /usr/bin/python3 /usr/bin/python

# Voltar para o usuário jenkins
USER jenkins

# Definir variáveis de ambiente para Python
ENV PYTHON=/usr/bin/python3
ENV PYTHONUNBUFFERED=1