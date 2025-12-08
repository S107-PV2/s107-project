# Instruções para Push da Imagem no Docker Hub (Questão 2)

## Pré-requisitos
1. Conta no Docker Hub: https://hub.docker.com/
2. Docker instalado e rodando
3. Projeto buildado localmente

## Passos

### 1. Login no Docker Hub
```bash
docker login
# Digite seu username e password do Docker Hub
```

### 2. Build da Imagem (se ainda não fez)
```bash
# A partir do diretório raiz do projeto
docker-compose build web
```

### 3. Tag da Imagem
```bash
# Formato: docker tag <imagem-local> <usuario-dockerhub>/<nome-repositorio>:<tag>
docker tag s107-project-main-web:latest <SEU-USUARIO>/flag-it:latest
docker tag s107-project-main-web:latest <SEU-USUARIO>/flag-it:1.0

```

### 4. Push para Docker Hub
```bash
docker push <SEU-USUARIO>/flag-it:latest
docker push <SEU-USUARIO>/flag-it:1.0

```

### 5. Verificar no Docker Hub
Acesse https://hub.docker.com/r/<SEU-USUARIO>/flag-it e verifique se a imagem está disponível.

## Testar a Imagem do Docker Hub

### Baixar e executar a imagem
```bash
# Pull da imagem
docker pull <SEU-USUARIO>/flag-it:latest

# Executar
docker run -d -p 8000:8000 --name flag-it-test <SEU-USUARIO>/flag-it:latest

# Testar
curl http://localhost:8000

# Parar e remover
docker stop flag-it-test
docker rm flag-it-test
```

## Atualizar docker-compose.yml (Opcional)

Se quiser usar a imagem do Docker Hub no docker-compose:

```yaml
services:
  web:
    image: <SEU-USUARIO>/flag-it:latest  # Ao invés de build: .
    container_name: s107-project-web
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      - redis
    networks:
      - app-network
```

## Comandos Úteis

```bash
# Ver imagens locais
docker images

# Ver tags de uma imagem
docker images | grep flag-it

# Remover imagem local
docker rmi <SEU-USUARIO>/flag-it:latest

# Logout do Docker Hub
docker logout
```

## Informações da Imagem

- **Nome sugerido**: flag-it
- **Tags recomendadas**: latest, 1.0
- **Base**: python:3.11-slim
- **Porta exposta**: 8000
- **Framework**: FastAPI + Uvicorn
- **Funcionalidade**: Jogo de adivinhação de bandeiras

## Notas Importantes

1. A imagem deve estar **pública** no Docker Hub para facilitar o acesso
2. Use tags versionadas (1.0, 1.1, etc.) além da tag `latest`
3. A imagem contém apenas a aplicação web, não Redis ou Jenkins
4. O docker-compose.yml atual usa `build: .` mas pode ser alterado para `image:`

```

## Questão 2 - Checklist

- [ ] Conta Docker Hub criada
- [ ] Login realizado com sucesso
- [ ] Imagem buildada localmente
- [ ] Imagem taggeada corretamente
- [ ] Push realizado com sucesso
- [ ] Imagem disponível publicamente no Docker Hub
- [ ] Imagem testada (pull + run)
- [ ] Link do repositório Docker Hub documentado

## Atualizar README com Link

Adicione no README.md:

```markdown
## 📦 Docker Hub

A imagem do projeto está disponível no Docker Hub:

**Repositório**: https://hub.docker.com/r/<SEU-USUARIO>/flag-it

**Pull da imagem**:
```bash
docker pull <SEU-USUARIO>/flag-it:latest
```

**Executar**:
```bash
docker run -d -p 8000:8000 <SEU-USUARIO>/flag-it:latest
```
```

## Troubleshooting

### "denied: requested access to the resource is denied"
- Certifique-se de estar logado: `docker login`
- Verifique se o username está correto na tag

### "unauthorized: incorrect username or password"
- Refaça o login: `docker logout` → `docker login`
- Verifique as credenciais

### Tag errada
```bash
# Remover tag incorreta
docker rmi <tag-errada>

# Criar tag correta
docker tag <imagem-local> <tag-correta>
```
