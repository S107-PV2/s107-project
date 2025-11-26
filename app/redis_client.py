"""
Cliente Redis para cache e persistência de dados.
Este arquivo mostra como usar o Redis no projeto.
"""
import os
import redis
from typing import Optional

# Configuração do Redis usando variáveis de ambiente
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Criar conexão com Redis
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=0,
    decode_responses=True  # Retorna strings ao invés de bytes
)


def get_streak(user_id: str = "default") -> int:
    """
    Obtém o streak (sequência de acertos) do usuário.
    
    Args:
        user_id: ID do usuário (padrão: "default")
        
    Returns:
        int: Número de acertos consecutivos
    """
    streak = redis_client.get(f"streak:{user_id}")
    return int(streak) if streak else 0


def increment_streak(user_id: str = "default") -> int:
    """
    Incrementa o streak do usuário quando acerta.
    
    Args:
        user_id: ID do usuário
        
    Returns:
        int: Novo valor do streak
    """
    return redis_client.incr(f"streak:{user_id}")


def reset_streak(user_id: str = "default") -> None:
    """
    Reseta o streak quando o usuário erra.
    
    Args:
        user_id: ID do usuário
    """
    redis_client.set(f"streak:{user_id}", 0)


def cache_country(country_name: str, country_data: dict, ttl: int = 3600) -> None:
    """
    Armazena dados de um país em cache.
    
    Args:
        country_name: Nome do país
        country_data: Dados do país (será convertido para JSON)
        ttl: Tempo de vida em segundos (padrão: 1 hora)
    """
    import json
    redis_client.setex(
        f"country:{country_name}",
        ttl,
        json.dumps(country_data)
    )


def get_cached_country(country_name: str) -> Optional[dict]:
    """
    Obtém dados de um país do cache.
    
    Args:
        country_name: Nome do país
        
    Returns:
        dict ou None: Dados do país ou None se não estiver em cache
    """
    import json
    data = redis_client.get(f"country:{country_name}")
    return json.loads(data) if data else None


def is_redis_available() -> bool:
    """
    Verifica se o Redis está disponível.
    
    Returns:
        bool: True se conectado, False caso contrário
    """
    try:
        redis_client.ping()
        return True
    except:
        return False


# Exemplo de uso:
if __name__ == "__main__":
    print(f"Conectando ao Redis em {REDIS_HOST}:{REDIS_PORT}...")
    
    if is_redis_available():
        print("✅ Redis conectado!")
        
        # Testar streak
        print(f"Streak atual: {get_streak()}")
        print(f"Incrementando streak: {increment_streak()}")
        print(f"Streak após incremento: {get_streak()}")
        reset_streak()
        print(f"Streak após reset: {get_streak()}")
    else:
        print("❌ Redis não está disponível")
