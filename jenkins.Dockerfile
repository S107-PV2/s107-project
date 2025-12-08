# Imagem base do Jenkins LTS
FROM jenkins/jenkins:lts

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