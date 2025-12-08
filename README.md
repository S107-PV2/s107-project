# FlagIt — Adivinhe a Bandeira

## 📋 Sobre o Projeto
FlagIt é um jogo web interativo onde você deve adivinhar o país correspondente à bandeira exibida. O projeto foi desenvolvido com um pipeline completo de CI/CD usando Jenkins, Docker e Docker Compose, atendendo aos requisitos da disciplina S107 - DevOps.

## ✨ Funcionalidades
- Exibe bandeiras aleatórias de países via API REST Countries
- Feedback imediato sobre a resposta do usuário
- Sistema de streak (sequência de acertos) persistido em Redis
- Interface responsiva usando HTML, CSS e JavaScript
- Backend em FastAPI com rotas RESTful
- Cache de dados com Redis
- Pipeline CI/CD automatizado com Jenkins

## 🎯 Requisitos Atendidos

### Questão 1 - CI/CD com Jenkins
- ✅ Sistema de software: Jogo de adivinhação de bandeiras (Flag-It)
- ✅ Repositório privado configurado
- ✅ Cobertura de testes: >90% (unitários e de integração)
- ✅ Gerenciador de dependências: setuptools/pip (não Maven)
- ✅ Jenkins em modo container via jenkins.Dockerfile
- ✅ Pipeline com etapas:
  - Execução de testes com pytest
  - Build (empacotamento com `python -m build`)
  - Notificação de usuários via e-mail
  - Artefatos armazenados no Jenkins
  - Script de notificação com EMAIL_DESTINO como variável de ambiente
  - Software instalado via Dockerfile
  - Pipeline definido via Jenkinsfile (não interface gráfica)

### Questão 2 - Docker Hub
- ✅ Imagem criada e pronta para push no Docker Hub

### Questão 3 - Docker Compose
- ✅ 4 containers:
  1. **web** - Aplicação FastAPI (via Dockerfile local)
  2. **redis** - Cache e persistência (via Docker Hub)
  3. **nginx** - Proxy reverso (via Docker Hub)
  4. **jenkins** - CI/CD (via jenkins.Dockerfile)
- ✅ Comunicação entre containers: web ↔ redis
- ✅ Volumes configurados para persistência

## 🏗️ Arquitetura

```
┌─────────────┐
│   Nginx     │ :80 (Proxy Reverso)
└──────┬──────┘
       │
┌──────▼──────┐      ┌─────────────┐
│     Web     │◄────►│    Redis    │
│  (FastAPI)  │ :8000│  (Cache)    │
└─────────────┘      └─────────────┘

┌─────────────┐
│   Jenkins   │ :8080 (CI/CD)
└─────────────┘
```

## 🚀 Como Executar

### Pré-requisitos
- Docker
- Docker Compose
- Git

### 1. Clonar o Repositório
```bash
git clone <seu-repositorio>
cd s107-project-main
```

### 2. Subir os Containers
```bash
docker-compose up -d --build
```

### 3. Acessar os Serviços
- **Aplicação Web**: http://localhost:8000
- **Nginx**: http://localhost:80
- **Jenkins**: http://localhost:8081
- **Redis**: localhost:6379

## 🧪 Testes

### Executar Testes Localmente
```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
.\venv\Scripts\Activate.ps1  # Windows

# Instalar dependências
pip install -r requirements.txt

# Executar testes com cobertura (90%+ obrigatório)
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing --cov-fail-under=90
```

### Ver Relatório de Cobertura
Os relatórios de cobertura são gerados em `reports/coverage_html/`

### Observações sobre Testes
- O projeto possui >90% de cobertura de testes ✅
- Testes unitários e de integração usando pytest
- Mock de APIs externas e Redis para testes determinísticos
- TestClient do FastAPI para simular requisições HTTP

## 📦 Build e Deploy

### Build do Pacote (setuptools)
```bash
pip install build
python -m build
# Gera dist/*.whl e dist/*.tar.gz
```

### Push para Docker Hub 
```bash
docker login
docker tag s107-project-main-web:latest <seu-usuario>/flag-it:latest
docker push <seu-usuario>/flag-it:latest
```

## 🔧 Configuração do Jenkins

### 1. Credenciais no Jenkins
- **EMAIL_DESTINO** (Secret text): seu-email@exemplo.com
- **mailtrap-smtp** (Username/Password): credenciais SMTP

### 2. Pipeline Automático
- Checkout → Setup Python → Install Deps → Tests (90%+) → Build → Artifacts → Notification
- Artefatos salvos: .whl, .tar.gz, relatórios de teste e cobertura

## 📧 Notificação
Script `scripts/shell.sh` com **EMAIL_DESTINO** como variável de ambiente

## 🗂️ Estrutura
```
├── app/              # Código da aplicação
├── tests/            # Testes (90%+ cobertura)
├── scripts/          # Scripts de notificação
├── Dockerfile        # Container web (via Dockerfile)
├── jenkins.Dockerfile # Jenkins com Python instalado
├── docker-compose.yml # 4 containers: web, redis, nginx, jenkins
└── Jenkinsfile       # Pipeline CI/CD
```

## 🔒 Volumes
- `jenkins_home`: Dados do Jenkins
- `redis_data`: Dados do Redis (persistência)

## 🌐 Comunicação
- **Web ↔ Redis**: Via `REDIS_HOST=redis`
- **Nginx ↔ Web**: Proxy reverso

## 📊 Artefatos Jenkins
- Pacotes: .whl, .tar.gz
- Relatórios: JUnit XML, HTML, Coverage

## 📝 Checklist Requisitos S107
- [x] Sistema funcional
- [x] 90%+ cobertura de testes
- [x] setuptools
- [x] Jenkins container com Python via Dockerfile
- [x] Pipeline: Testes → Build → Artifacts → Notification
- [x] E-mail não hardcoded (variável ambiente)
- [x] Pipeline via Jenkinsfile
- [x] 4 containers: web (dockerfile), redis (dockerhub), nginx, jenkins
- [x] Comunicação web↔redis
- [x] Volumes persistentes

## 👨‍💻 Autors
- Bianca Ribeiro de Souza
- Felipe Santos de Souza
- Lavínia Vitória Ribeiro Amaral
- Thomas Victor Dias Carvalho

## 🚩 Feature Flags - Sistema de Toggles

O projeto implementa um sistema de **Feature Flags** (Feature Toggles) para controle de funcionalidades em tempo real, uma prática de DevOps que permite:
- **A/B Testing**: Habilitar features apenas para um grupo de usuários
- **Zero-Downtime Deployments**: Implementar código novo desabilitado e ativá-lo quando estiver pronto
- **Rollback Instantâneo**: Desabilitar features problemáticas sem redeploy
- **Continuous Delivery**: Separar deploy de release

### 🔧 Arquitetura
- **Armazenamento**: Redis (chave-valor persistente)
- **Fallback Seguro**: Se Redis falhar, usa valores padrão do código
- **API RESTful**: Endpoints para gerenciar flags

### 📋 Feature Flags Disponíveis

|           Flag           |            Descrição            | Padrão |
|--------------------------|---------------------------------|--------|
| `enable_streak_system`   | Sistema de sequência de acertos | `true` |
| `enable_redis_cache`     | Cache de dados no Redis         | `true` |
| `enable_difficulty_mode` | Modo de dificuldade (futuro)    | `false`|
| `enable_hints`           | Sistema de dicas (futuro)       | `false`|

### 🌐 Endpoints da API

#### Listar Todas as Flags
```bash
GET /api/flags

# Resposta:
{
  "enable_streak_system": true,
  "enable_redis_cache": true,
  "enable_difficulty_mode": false,
  "enable_hints": false
}
```

#### Obter Uma Flag Específica
```bash
GET /api/flags/enable_streak_system

# Resposta:
{
  "flag_name": "enable_streak_system",
  "enabled": true
}
```

#### Atualizar Uma Flag
```bash
POST /api/flags/enable_streak_system
Content-Type: application/json

{
  "enabled": false
}

# Resposta:
{
  "message": "Flag 'enable_streak_system' atualizada com sucesso",
  "flag_name": "enable_streak_system",
  "enabled": false
}
```

### 💡 Exemplo de Uso

#### Desabilitar Sistema de Streak em Produção
```bash
# Desabilitar sem redeploy
curl -X POST http://localhost:8000/api/flags/enable_streak_system \
  -H "Content-Type: application/json" \
  -d '{"enabled": false}'

# Usuários param de ver/acumular streak imediatamente

# Reabilitar quando o problema for corrigido
curl -X POST http://localhost:8000/api/flags/enable_streak_system \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'
```

#### Implementar Nova Feature Gradualmente
```bash
# 1. Fazer deploy do código com flag desabilitada
#    (código está em produção, mas inativo)

# 2. Testar internamente habilitando via API
curl -X POST http://localhost:8000/api/flags/enable_hints \
  -H "Content-Type: application/json" \
  -d '{"enabled": true}'

# 3. Monitorar métricas

# 4. Se tudo OK, manter habilitado
# 5. Se houver problemas, desabilitar instantaneamente
curl -X POST http://localhost:8000/api/flags/enable_hints \
  -H "Content-Type: application/json" \
  -d '{"enabled": false}'
```

### 🧪 Testes de Feature Flags

O sistema possui cobertura completa de testes:

```bash
# Testes unitários do FeatureFlagManager
pytest tests/test_feature_flags.py -v

# Testes de integração dos endpoints
pytest tests/test_feature_flags_integration.py -v
```

**20 novos testes adicionados**, cobrindo:
- ✅ Leitura/escrita de flags no Redis
- ✅ Fallback para valores padrão quando Redis está indisponível
- ✅ Validação de tipos nos endpoints (FastAPI Pydantic)
- ✅ Integração com sistema de streak
- ✅ Tratamento de erros gracioso

### 📊 Benefícios para DevOps

1. **Redução de Risco**: Features podem ser desabilitadas instantaneamente se causarem problemas
2. **Testes em Produção**: Feature pode ser habilitada apenas para equipe interna primeiro
3. **Separação Deploy/Release**: Código vai para produção desabilitado, ativa depois
4. **Métricas A/B**: Habilitar para 50% dos usuários e comparar comportamento
5. **Conformidade**: Desabilitar features em ambientes regulados sem redeploy

### 🔐 Segurança

- ⚠️ **Produção**: Recomenda-se adicionar autenticação nos endpoints `/api/flags/*`
- Use API Gateway (Kong, AWS API Gateway) ou middleware FastAPI para proteger
- Exemplo com FastAPI Depends:

```python
from fastapi import Depends, HTTPException, Header

async def verify_admin_token(x_admin_token: str = Header()):
    if x_admin_token != os.getenv("ADMIN_TOKEN"):
        raise HTTPException(status_code=403, detail="Não autorizado")

@router.post("/api/flags/{flag_name}", dependencies=[Depends(verify_admin_token)])
async def update_feature_flag(...):
    ...
```

Para rodar os testes do projeto, utilize o framework `pytest`. Os testes utilizam o `TestClient` do FastAPI para simular requisições HTTP à aplicação, permitindo validar as rotas e respostas do servidor. Além disso, funções assíncronas são mockadas para garantir que os testes sejam determinísticos e independentes de fatores externos.

### Passos para rodar os testes:
1. Certifique-se de que o ambiente virtual está ativado.
2. Instale as dependências de teste (se houver um arquivo `requirements-test.txt` ou similar):
   ```bash
   pip install -r requirements-test.txt
   ```
3. Execute os testes com:
   ```bash
   pytest
   ```

### Observações:
- O uso do `TestClient` permite testar rotas FastAPI sem a necessidade de rodar o servidor manualmente.
- Para funções assíncronas, utilize mocks com bibliotecas como `unittest.mock` para simular o comportamento esperado e controlar os retornos durante os testes.

## Questão 2 — Imagem Docker Publicada no Docker Hub

A imagem referente ao sistema desenvolvido no projeto de DevOps está disponível publicamente no Docker Hub.

**Repositório Docker Hub:**  
[![Docker Hub](https://img.shields.io/badge/Docker%20Hub-felipesouzasi%2Fprojeto--devops-blue)](https://hub.docker.com/r/felipesouzasi/projeto-devops)


**Tag utilizada:** `1.0`

### Para baixar a imagem:
```bash
docker pull felipesouzasi/projeto-devops:1.0
```

## Licença
Este projeto está licenciado sob a Licença MIT. Veja o arquivo LICENSE para mais detalhes.
