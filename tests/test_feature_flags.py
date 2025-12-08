"""
Testes para o sistema de Feature Flags
"""

import pytest
from unittest.mock import MagicMock, patch
from app.feature_flags import FeatureFlagManager


class TestFeatureFlagManager:
    """Testes da classe FeatureFlagManager"""
    
    @pytest.fixture
    def mock_redis(self):
        """Cria um mock do Redis client"""
        redis_mock = MagicMock()
        return redis_mock
    
    @pytest.fixture
    def feature_flags(self, mock_redis):
        """Cria uma instância do FeatureFlagManager com Redis mockado"""
        return FeatureFlagManager(mock_redis)
    
    def test_get_flag_from_redis(self, feature_flags, mock_redis):
        """Testa obtenção de flag que existe no Redis"""
        mock_redis.get.return_value = "true"
        
        result = feature_flags.get_flag("enable_streak_system")
        
        assert result is True
        mock_redis.get.assert_called_once_with("feature_flag:enable_streak_system")
    
    def test_get_flag_disabled_from_redis(self, feature_flags, mock_redis):
        """Testa obtenção de flag desabilitada no Redis"""
        mock_redis.get.return_value = "false"
        
        result = feature_flags.get_flag("enable_streak_system")
        
        assert result is False
        mock_redis.get.assert_called_once_with("feature_flag:enable_streak_system")
    
    def test_get_flag_uses_default_when_not_in_redis(self, feature_flags, mock_redis):
        """Testa que usa valor padrão quando flag não existe no Redis"""
        mock_redis.get.return_value = None
        
        result = feature_flags.get_flag("enable_streak_system")
        
        # Valor padrão de enable_streak_system é True
        assert result is True
    
    def test_get_flag_unknown_defaults_to_false(self, feature_flags, mock_redis):
        """Testa que flag desconhecida retorna False"""
        mock_redis.get.return_value = None
        
        result = feature_flags.get_flag("unknown_flag")
        
        assert result is False
    
    def test_get_flag_handles_redis_error(self, feature_flags, mock_redis):
        """Testa que erros do Redis são tratados graciosamente"""
        mock_redis.get.side_effect = Exception("Redis connection error")
        
        result = feature_flags.get_flag("enable_streak_system")
        
        # Deve retornar valor padrão mesmo com erro
        assert result is True
    
    def test_set_flag_enables_feature(self, feature_flags, mock_redis):
        """Testa habilitar uma feature flag"""
        result = feature_flags.set_flag("enable_difficulty_mode", True)
        
        assert result is True
        mock_redis.set.assert_called_once_with("feature_flag:enable_difficulty_mode", "true")
    
    def test_set_flag_disables_feature(self, feature_flags, mock_redis):
        """Testa desabilitar uma feature flag"""
        result = feature_flags.set_flag("enable_streak_system", False)
        
        assert result is True
        mock_redis.set.assert_called_once_with("feature_flag:enable_streak_system", "false")
    
    def test_set_flag_handles_redis_error(self, feature_flags, mock_redis):
        """Testa que erros ao setar flag são tratados"""
        mock_redis.set.side_effect = Exception("Redis write error")
        
        result = feature_flags.set_flag("enable_hints", True)
        
        assert result is False
    
    def test_get_all_flags(self, feature_flags, mock_redis):
        """Testa obtenção de todas as flags"""
        # Configurar mock para retornar valores diferentes
        def mock_get(key):
            if "enable_streak_system" in key:
                return "true"
            elif "enable_redis_cache" in key:
                return "true"
            elif "enable_difficulty_mode" in key:
                return "false"
            elif "enable_hints" in key:
                return "false"
            return None
        
        mock_redis.get.side_effect = mock_get
        
        all_flags = feature_flags.get_all_flags()
        
        assert all_flags["enable_streak_system"] is True
        assert all_flags["enable_redis_cache"] is True
        assert all_flags["enable_difficulty_mode"] is False
        assert all_flags["enable_hints"] is False
        assert len(all_flags) == 4
    
    def test_initialize_defaults_creates_missing_flags(self, feature_flags, mock_redis):
        """Testa que initialize_defaults cria flags que não existem"""
        # Simular que nenhuma flag existe no Redis
        mock_redis.get.return_value = None
        
        feature_flags.initialize_defaults()
        
        # Deve ter chamado set para cada flag padrão
        assert mock_redis.set.call_count == 4
    
    def test_initialize_defaults_skips_existing_flags(self, feature_flags, mock_redis):
        """Testa que initialize_defaults não sobrescreve flags existentes"""
        # Simular que todas as flags já existem
        mock_redis.get.return_value = "true"
        
        feature_flags.initialize_defaults()
        
        # Não deve ter chamado set para nenhuma flag
        mock_redis.set.assert_not_called()
    
    def test_initialize_defaults_handles_errors_gracefully(self, feature_flags, mock_redis):
        """Testa que erros durante inicialização não quebram a aplicação"""
        mock_redis.get.side_effect = Exception("Redis error")
        
        # Não deve lançar exceção
        try:
            feature_flags.initialize_defaults()
        except Exception as e:
            pytest.fail(f"initialize_defaults não deveria lançar exceção: {e}")
    
    def test_default_flags_configuration(self, feature_flags):
        """Testa que as flags padrão estão configuradas corretamente"""
        defaults = feature_flags.default_flags
        
        assert "enable_streak_system" in defaults
        assert "enable_redis_cache" in defaults
        assert "enable_difficulty_mode" in defaults
        assert "enable_hints" in defaults
        
        # Verificar valores padrão esperados
        assert defaults["enable_streak_system"] is True
        assert defaults["enable_redis_cache"] is True
        assert defaults["enable_difficulty_mode"] is False
        assert defaults["enable_hints"] is False
