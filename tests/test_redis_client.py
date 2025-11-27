import app.redis_client as rc

class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value

    def incr(self, key):
        value = int(self.data.get(key, 0)) + 1
        self.data[key] = value
        return value

    def setex(self, key, ttl, value):
        # Ignora TTL, apenas salva
        self.data[key] = value

    def ping(self):
        return True

def test_get_streak_default_zero(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    assert rc.get_streak() == 0

def test_increment_streak(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    value = rc.increment_streak()
    assert value == 1
    assert rc.get_streak() == 1

def test_reset_streak(monkeypatch):
    fake = FakeRedis()
    fake.set("streak:default", 5)

    monkeypatch.setattr(rc, "redis_client", fake)

    rc.reset_streak()
    assert rc.get_streak() == 0

def test_cache_and_get_country(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    country = {"name": "Brasil", "capital": "Brasília"}

    rc.cache_country("Brasil", country)
    cached = rc.get_cached_country("Brasil")

    assert cached == country

def test_get_cached_country_not_found(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    result = rc.get_cached_country("Argentina")
    assert result is None

def test_is_redis_available_true(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    assert rc.is_redis_available() is True

def test_is_redis_available_false(monkeypatch):
    class BrokenRedis:
        def ping(self):
            raise Exception("Redis down")

    monkeypatch.setattr(rc, "redis_client", BrokenRedis())

    assert rc.is_redis_available() is False

def test_get_cached_country_invalid_json(monkeypatch):
    fake = FakeRedis()
    
    # Simula cache com JSON quebrado
    fake.data["country:Brasil"] = "{invalid_json}"

    monkeypatch.setattr(rc, "redis_client", fake)

    try:
        result = rc.get_cached_country("Brasil")
    except:
        result = None

    assert result is None

def test_streak_with_custom_user(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(rc, "redis_client", fake)

    rc.increment_streak("user123")
    rc.increment_streak("user123")

    assert rc.get_streak("user123") == 2