# Configuração Completa do Jenkins - Guia Passo a Passo

## 🎯 Objetivo
Configurar o Jenkins para executar o pipeline CI/CD automaticamente, atendendo todos os requisitos da Questão 1.

## 📋 Pré-requisitos
- Docker e Docker Compose instalados
- Projeto com docker-compose rodando
- Acesso ao Jenkins: http://localhost:8081

## 🚀 Passo 1: Iniciar o Jenkins

```bash
# Subir os containers
docker-compose up -d

# Aguardar Jenkins inicializar (pode levar 1-2 minutos)
docker logs -f s107-project-jenkins
```

## 🔑 Passo 2: Desbloquear Jenkins (Primeira Vez)

### Obter senha inicial
```bash
docker exec s107-project-jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

### Acessar Jenkins
1. Abra: http://localhost:8081
2. Cole a senha inicial
3. Clique em "Continue"

### Instalar plugins
1. Selecione "Install suggested plugins"
2. Aguarde instalação completa

### Criar admin user
1. Preencha os dados:
   - Username: admin
   - Password: admin (ou outra senha)
   - Full name: Admin
   - Email: admin@localhost
2. Clique "Save and Continue"
3. "Save and Finish" → "Start using Jenkins"

## 🔐 Passo 3: Configurar Credenciais

### 3.1. Credencial EMAIL_DESTINO

1. Dashboard → Manage Jenkins → Credentials
2. (global) → Add Credentials
3. Preencher:
   - **Kind**: Secret text
   - **Scope**: Global
   - **Secret**: seu-email@exemplo.com (e-mail que receberá notificações)
   - **ID**: `EMAIL_DESTINO` (exatamente assim)
   - **Description**: Email destino para notificações
4. Criar

### 3.2. Credencial Mailtrap SMTP

#### Obter credenciais Mailtrap (gratuito)
1. Acesse: https://mailtrap.io/
2. Crie conta gratuita
3. Acesse "Email Testing" → "Inboxes" → "My Inbox"
4. Copie as credenciais SMTP:
   - Host: sandbox.smtp.mailtrap.io
   - Port: 2525
   - Username: (ex: a1b2c3d4e5f6g7)
   - Password: (ex: 1234567890abcdef)

#### Adicionar no Jenkins
1. Dashboard → Manage Jenkins → Credentials
2. (global) → Add Credentials
3. Preencher:
   - **Kind**: Username with password
   - **Scope**: Global
   - **Username**: (username do Mailtrap)
   - **Password**: (password do Mailtrap)
   - **ID**: `mailtrap-smtp` (exatamente assim)
   - **Description**: Credenciais SMTP Mailtrap
4. Criar

### 3.3. Credencial GitHub (se repositório privado)

1. Gerar Personal Access Token no GitHub:
   - GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
   - Generate new token (classic)
   - Selecionar scopes: repo (todos)
   - Copiar token

2. Adicionar no Jenkins:
   - Kind: Username with password
   - Username: seu-usuario-github
   - Password: (colar o token)
   - ID: `github-pat` ou `PAT_Jenkins`
   - Description: GitHub Personal Access Token

## 📦 Passo 4: Criar Pipeline

### 4.1. Criar novo Job
1. Dashboard → New Item
2. Nome: `FlagIt-Pipeline` (ou outro nome)
3. Tipo: **Pipeline**
4. OK

### 4.2. Configurar Pipeline

#### General
- [x] GitHub project (opcional)
  - Project url: https://github.com/SEU-USUARIO/SEU-REPO

#### Build Triggers (opcional)
- [ ] GitHub hook trigger for GITScm polling (para CI automático)
- [ ] Poll SCM: `H/5 * * * *` (verificar a cada 5 minutos)

#### Pipeline
1. **Definition**: Pipeline script from SCM
2. **SCM**: Git
3. **Repository URL**: 
   - Se público: `https://github.com/SEU-USUARIO/SEU-REPO.git`
   - Se privado: `https://github.com/SEU-USUARIO/SEU-REPO.git`
4. **Credentials**: 
   - Se privado: Selecionar `github-pat` ou `PAT_Jenkins`
   - Se público: deixar em branco (- none -)
5. **Branch Specifier**: `*/main` (ou `*/master`)
6. **Script Path**: `Jenkinsfile`
7. **Lightweight checkout**: [ ] (não marcar)

#### Salvar
Clique em "Save"

## ▶️ Passo 5: Executar Pipeline

### Primeira Execução
1. No job criado, clique "Build Now"
2. Acompanhe: "Build History" → #1 → "Console Output"

### Etapas Esperadas
1. ✅ Checkout (clonar código)
2. ✅ Setup Python Environment (criar venv)
3. ✅ Install Dependencies (pip install)
4. ✅ Run Tests (pytest com 90%+ cobertura)
5. ✅ Build (python -m build)
6. ✅ Archive Artifacts (salvar .whl, relatórios)
7. ✅ Notification (enviar e-mail)

### Verificar Artefatos
1. Build → Artifacts
2. Devem aparecer:
   - dist/flag_it-0.1.0-py3-none-any.whl
   - dist/flag-it-0.1.0.tar.gz
   - reports/report.xml
   - reports/report.html
   - reports/coverage.xml
   - reports/coverage_html/

### Verificar E-mail
1. Acesse Mailtrap: https://mailtrap.io/inboxes
2. Deve ter recebido e-mail com: "✅ O pipeline foi executado com sucesso!"

## 🔧 Passo 6: Verificar Python no Jenkins

Se houver erro relacionado ao Python:

```bash
# Entrar no container Jenkins
docker exec -it s107-project-jenkins bash

# Verificar Python
python3 --version
# Deve mostrar: Python 3.x.x

# Verificar pip
pip3 --version

# Verificar venv
python3 -m venv --help
```

Se Python não estiver instalado, o jenkins.Dockerfile precisa ser reconstruído:

```bash
docker-compose down jenkins
docker-compose up -d --build jenkins
```

## 📊 Passo 7: Ver Relatórios

### Relatório de Testes
1. Build → Artifacts → reports/report.html
2. Clique para visualizar

### Relatório de Cobertura
1. Build → Artifacts → reports/coverage_html/index.html
2. Clique para visualizar
3. Deve mostrar >90% de cobertura

## 🔄 Passo 8: CI Automático (Opcional)

Para executar pipeline automaticamente a cada push:

### No GitHub
1. Repositório → Settings → Webhooks → Add webhook
2. Payload URL: `http://SEU-IP:8080/github-webhook/`
3. Content type: application/json
4. Events: Just the push event
5. Active: ✅

### No Jenkins
1. Job → Configure → Build Triggers
2. [x] GitHub hook trigger for GITScm polling

## ✅ Checklist de Verificação

### Configuração
- [ ] Jenkins acessível em http://localhost:8080
- [ ] Credencial EMAIL_DESTINO criada
- [ ] Credencial mailtrap-smtp criada
- [ ] Credencial GitHub criada (se privado)

### Pipeline
- [ ] Job Pipeline criado
- [ ] Jenkinsfile configurado como source
- [ ] Repositório Git configurado
- [ ] Branch correto especificado

### Execução
- [ ] Pipeline executou com sucesso
- [ ] Todos os testes passaram
- [ ] Cobertura ≥ 90%
- [ ] Build gerou pacotes .whl e .tar.gz
- [ ] Artefatos foram arquivados
- [ ] E-mail foi enviado

### Requisitos da Questão 1
- [ ] Jenkins em modo container ✅ (jenkins.Dockerfile)
- [ ] Pipeline com execução de testes ✅
- [ ] Pipeline com build/empacotamento ✅
- [ ] Pipeline com notificação ✅
- [ ] Artefatos armazenados ✅
- [ ] E-mail não hardcoded ✅ (variável ambiente)
- [ ] Software instalado via Dockerfile ✅ (Python, pip, pytest)
- [ ] Pipeline via Jenkinsfile ✅ (não GUI)

## 🐛 Troubleshooting

### Erro: "Python not found"
```bash
# Reconstruir Jenkins com Python
docker-compose down jenkins
docker-compose up -d --build jenkins
docker exec -it s107-project-jenkins python3 --version
```

### Erro: "Credentials not found"
- Verificar se ID das credenciais está correto:
  - `EMAIL_DESTINO` (exato)
  - `mailtrap-smtp` (exato)
- Recriar credenciais se necessário

### Erro: "Repository not found"
- Verificar URL do repositório
- Verificar se é privado → precisa de credencial
- Verificar se credencial GitHub está correta

### Erro: "Tests failed"
```bash
# Executar testes localmente para debug
docker-compose exec web pytest tests/ -v
```

### Erro: "Coverage below 90%"
- Adicionar mais testes
- Verificar arquivos não cobertos
- Executar: `pytest --cov=app --cov-report=term-missing`

### Erro: "Build failed"
- Verificar pyproject.toml
- Instalar build: `pip install build`
- Testar: `python -m build`

### E-mail não chega
- Verificar credenciais Mailtrap
- Verificar logs do Jenkins
- Verificar variável EMAIL_DESTINO
- Verificar script shell.sh tem permissão de execução

## 📝 Comandos Úteis

```bash
# Ver logs do Jenkins
docker logs -f s107-project-jenkins

# Reiniciar Jenkins
docker-compose restart jenkins

# Entrar no container Jenkins
docker exec -it s107-project-jenkins bash

# Ver processos Python no Jenkins
docker exec s107-project-jenkins ps aux | grep python

# Limpar workspace Jenkins
# Dashboard → Job → Workspace → Wipe Out Workspace
```

## 🎓 Referências

- Jenkins Documentation: https://www.jenkins.io/doc/
- Mailtrap: https://mailtrap.io/
- pytest: https://docs.pytest.org/
- Python build: https://pypa-build.readthedocs.io/

## 📞 Suporte

Se encontrar problemas:
1. Verificar logs: `docker logs s107-project-jenkins`
2. Verificar Console Output do build
3. Testar comandos manualmente no container
4. Verificar credenciais no Jenkins
