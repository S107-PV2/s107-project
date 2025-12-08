# 🚀 Guia Rápido de Execução - Projeto S107

## ⚡ Início Rápido (5 minutos)

### 1. Subir todos os containers
```powershell
cd "c:\Users\ribei\OneDrive\Área de Trabalho\s107-np3-main\s107-project-main"
docker-compose up -d --build
```

### 2. Aguardar inicialização
```powershell
# Ver status dos containers
docker-compose ps

# Ver logs (Ctrl+C para sair)
docker-compose logs -f
```

### 3. Testar aplicação
```powershell
# Testar aplicação web
curl http://localhost:8000

# Ou abrir no navegador
start http://localhost:8000
```

### 4. Verificar Redis
```powershell
# Testar conexão Redis
curl http://localhost:8000/redis/status

# Deve retornar: {"status":"connected","redis_enabled":true}
```

### 5. Acessar Jenkins
```powershell
# Abrir Jenkins
start http://localhost:8080

# Obter senha inicial (primeira vez)
docker exec s107-project-jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

---

## 🧪 Testar Localmente (sem Docker)

### 1. Criar ambiente virtual
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Instalar dependências
```powershell
pip install -r requirements.txt
```

### 3. Executar testes
```powershell
# Testes com cobertura
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing

# Ver relatório
start reports\coverage_html\index.html
```

### 4. Build do pacote
```powershell
pip install build
python -m build

# Ver pacotes gerados
dir dist\
```

### 5. Executar aplicação
```powershell
cd app
uvicorn main:app --reload
# Acessar: http://localhost:8000
```

---

## 📦 Docker Hub (Questão 2)

### Build e Push
```powershell
# 1. Build da imagem
docker-compose build web

# 2. Login Docker Hub
docker login

# 3. Tag da imagem (SUBSTITUIR <seu-usuario>)
docker tag s107-project-main-web:latest <seu-usuario>/flag-it:latest
docker tag s107-project-main-web:latest <seu-usuario>/flag-it:1.0

# 4. Push
docker push <seu-usuario>/flag-it:latest
docker push <seu-usuario>/flag-it:1.0

# 5. Verificar
start https://hub.docker.com/r/<seu-usuario>/flag-it
```

### Testar imagem do Docker Hub
```powershell
# Pull
docker pull <seu-usuario>/flag-it:latest

# Run
docker run -d -p 8001:8000 --name test-flag-it <seu-usuario>/flag-it:latest

# Testar
curl http://localhost:8001

# Limpar
docker stop test-flag-it
docker rm test-flag-it
```

---

## 🔧 Jenkins - Setup Rápido

### 1. Primeira configuração
```powershell
# Senha inicial
docker exec s107-project-jenkins cat /var/jenkins_home/secrets/initialAdminPassword

# Copiar senha e abrir Jenkins
start http://localhost:8080
```

### 2. Configurar credenciais no Jenkins

**Via interface:**
1. Manage Jenkins → Credentials → Global → Add Credentials

**EMAIL_DESTINO** (Secret text):
```
Kind: Secret text
Secret: seu-email@exemplo.com
ID: EMAIL_DESTINO
```

**mailtrap-smtp** (Username/Password):
```
Kind: Username with password
Username: (seu username Mailtrap)
Password: (sua password Mailtrap)
ID: mailtrap-smtp
```

### 3. Criar Pipeline
1. New Item → Pipeline → OK
2. Pipeline → Definition: Pipeline script from SCM
3. SCM: Git
4. Repository URL: seu-repositorio-github
5. Branch: */main
6. Script Path: Jenkinsfile
7. Save → Build Now

### 4. Ver resultado
- Build #1 → Console Output
- Artifacts: dist/*.whl, reports/*.html
- Mailtrap: Verificar e-mail recebido

---

## 🔍 Comandos de Verificação

### Status dos containers
```powershell
docker-compose ps
```

### Logs
```powershell
# Todos os containers
docker-compose logs -f

# Container específico
docker-compose logs -f web
docker-compose logs -f redis
docker-compose logs -f jenkins
```

### Entrar nos containers
```powershell
# Web
docker exec -it s107-project-web bash

# Redis
docker exec -it s107-project-redis redis-cli

# Jenkins
docker exec -it s107-project-jenkins bash
```

### Testar comunicação web↔redis
```powershell
# Status Redis
curl http://localhost:8000/redis/status

# Streak atual
curl http://localhost:8000/redis/streak

# Reset streak
curl -X POST http://localhost:8000/redis/reset
```

### Verificar volumes
```powershell
# Listar volumes
docker volume ls

# Inspecionar volume
docker volume inspect s107-project-main_jenkins_home
docker volume inspect s107-project-main_redis_data
```

---

## 🧹 Limpeza

### Parar containers
```powershell
docker-compose down
```

### Parar e remover volumes
```powershell
docker-compose down -v
```

### Remover tudo e reconstruir
```powershell
docker-compose down -v
docker-compose up -d --build
```

### Limpar Docker completo (CUIDADO!)
```powershell
# Remove todos os containers parados
docker container prune -f

# Remove todas as imagens não usadas
docker image prune -a -f

# Remove todos os volumes não usados
docker volume prune -f

# Remove tudo
docker system prune -a --volumes -f
```

---

## 📊 Testes de Cobertura

### Executar e ver relatório
```powershell
# Ativar venv
.\venv\Scripts\Activate.ps1

# Executar testes
pytest tests/ --cov=app --cov-report=html --cov-report=term

# Abrir relatório
start reports\coverage_html\index.html
```

### Verificar cobertura mínima
```powershell
# Falha se <90%
pytest tests/ --cov=app --cov-fail-under=90
```

---

## 🌐 URLs Importantes

| Serviço | URL | Porta |
|---------|-----|-------|
| Aplicação Web | http://localhost:8000 | 8000 |
| Nginx | http://localhost:80 | 80 |
| Jenkins | http://localhost:8080 | 8080 |
| Redis | localhost | 6379 |

### Endpoints da API
- `GET /` - Página principal do jogo
- `POST /guess` - Enviar palpite
- `GET /get_names` - Lista de países
- `GET /redis/status` - Status do Redis
- `GET /redis/streak` - Streak atual
- `POST /redis/reset` - Resetar streak

---

## 🆘 Problemas Comuns

### Porta já em uso
```powershell
# Ver o que está usando a porta
netstat -ano | findstr :8080
netstat -ano | findstr :8000

# Matar processo (substitua <PID>)
taskkill /PID <PID> /F
```

### Containers não sobem
```powershell
# Ver erros
docker-compose logs

# Reconstruir
docker-compose down -v
docker-compose up -d --build
```

### Jenkins não encontra Python
```powershell
# Verificar Python no Jenkins
docker exec s107-project-jenkins python3 --version

# Se não funcionar, reconstruir
docker-compose down jenkins
docker-compose up -d --build jenkins
```

### Redis não conecta
```powershell
# Verificar Redis
docker exec -it s107-project-redis redis-cli ping
# Deve retornar: PONG

# Ver logs
docker-compose logs redis
```

### Testes falhando
```powershell
# Ver testes detalhados
pytest tests/ -v

# Ver apenas testes que falharam
pytest tests/ --lf

# Ver traceback completo
pytest tests/ --tb=long
```

---

## ✅ Checklist de Verificação

### Antes de entregar
- [ ] `docker-compose up -d --build` funciona
- [ ] 4 containers rodando (web, redis, nginx, jenkins)
- [ ] http://localhost:8000 acessível
- [ ] Redis conectando: `curl http://localhost:8000/redis/status`
- [ ] Testes passando: `pytest tests/`
- [ ] Cobertura ≥90%: `pytest --cov=app --cov-fail-under=90`
- [ ] Build funciona: `python -m build`
- [ ] Jenkins acessível: http://localhost:8080
- [ ] Pipeline Jenkins configurado
- [ ] Credenciais Jenkins (EMAIL_DESTINO, mailtrap-smtp)
- [ ] Pipeline executado com sucesso
- [ ] Artefatos salvos no Jenkins
- [ ] E-mail recebido no Mailtrap
- [ ] Imagem no Docker Hub (opcional)
- [ ] README.md atualizado
- [ ] Documentação completa

---

## 📚 Documentação Completa

- `README.md` - Visão geral do projeto
- `JENKINS_SETUP.md` - Configuração detalhada do Jenkins
- `DOCKER_HUB_INSTRUCTIONS.md` - Como fazer push no Docker Hub
- `CHANGELOG.md` - Resumo de todas as alterações
- `QUICK_START.md` - Este arquivo

---

## 🎯 Ordem Recomendada de Execução

1. ✅ Subir containers: `docker-compose up -d --build`
2. ✅ Verificar aplicação: http://localhost:8000
3. ✅ Testar Redis: `curl http://localhost:8000/redis/status`
4. ✅ Configurar Jenkins: Seguir `JENKINS_SETUP.md`
5. ✅ Executar pipeline no Jenkins
6. ✅ Verificar artefatos e e-mail
7. ✅ (Opcional) Push Docker Hub: Seguir `DOCKER_HUB_INSTRUCTIONS.md`
8. ✅ Testar tudo localmente

---

## 💡 Dicas

- Use `docker-compose logs -f` para debug em tempo real
- Mantenha Mailtrap aberto para ver e-mails
- Salve a senha inicial do Jenkins
- Faça backup dos volumes antes de `docker-compose down -v`
- Teste o pipeline várias vezes para garantir consistência

---

**Status**: ✅ PROJETO 100% FUNCIONAL
**Tempo estimado**: 15-30 minutos (primeira vez)
