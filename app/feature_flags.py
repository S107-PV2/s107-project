"""
Feature Flags Manager - Sistema de Feature Toggles para DevOps

Permite ligar/desligar funcionalidades sem redeploy, facilitando:
- A/B testing
- Continuous delivery
- Zero-downtime deployments
- Rollback instantâneo de features
"""

from typing import Dict, Any
import json


class FeatureFlagManager:
    """Gerenciador de Feature Flags usando Redis"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.prefix = "feature_flag:"
        
        # Feature flags padrão (fallback se Redis falhar)
        self.default_flags = {
            "enable_streak_system": True,
            "enable_redis_cache": True,
            "enable_difficulty_mode": False,  # Nova feature para futuro
            "enable_hints": False,  # Nova feature para futuro
        }
    
    def get_flag(self, flag_name: str) -> bool:
        """
        Obtém o valor de uma feature flag
        
        Args:
            flag_name: Nome da flag (ex: 'enable_streak_system')
            
        Returns:
            bool: True se habilitada, False se desabilitada
        """
        try:
            key = f"{self.prefix}{flag_name}"
            value = self.redis.get(key)
            
            if value is None:
                # Se não existe no Redis, usa valor padrão
                return self.default_flags.get(flag_name, False)
            
            # Converte string 'true'/'false' para bool
            return value.lower() == 'true'
        except Exception as e:
            print(f"[WARN] Erro ao buscar flag '{flag_name}': {e}. Usando valor padrão.")
            return self.default_flags.get(flag_name, False)
    
    def set_flag(self, flag_name: str, enabled: bool) -> bool:
        """
        Define o valor de uma feature flag
        
        Args:
            flag_name: Nome da flag
            enabled: True para habilitar, False para desabilitar
            
        Returns:
            bool: True se sucesso, False se erro
        """
        try:
            key = f"{self.prefix}{flag_name}"
            value = 'true' if enabled else 'false'
            self.redis.set(key, value)
            return True
        except Exception as e:
            print(f"[ERROR] Erro ao definir flag '{flag_name}': {e}")
            return False
    
    def get_all_flags(self) -> Dict[str, bool]:
        """
        Retorna todas as feature flags e seus valores
        
        Returns:
            Dict com nome da flag e seu status (True/False)
        """
        flags = {}
        
        for flag_name in self.default_flags.keys():
            flags[flag_name] = self.get_flag(flag_name)
        
        return flags
    
    def initialize_defaults(self):
        """
        Inicializa flags padrão no Redis (apenas se não existirem)
        """
        try:
            for flag_name, default_value in self.default_flags.items():
                key = f"{self.prefix}{flag_name}"
                
                # Só define se não existir no Redis
                if self.redis.get(key) is None:
                    self.set_flag(flag_name, default_value)
                    print(f"[INFO] Flag '{flag_name}' inicializada com valor: {default_value}")
        except Exception as e:
            print(f"[WARN] Erro ao inicializar flags padrão: {e}")
