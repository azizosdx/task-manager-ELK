"""
Service de connexion et gestion du cache Redis
"""
import redis
import json
import logging
from config import REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, REDIS_CACHE_TTL

logger = logging.getLogger(__name__)

# Client Redis global
redis_client = None


def get_redis_client():
    """Initialise et retourne le client Redis"""
    global redis_client
    if redis_client is None:
        try:
            redis_client = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                password=REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5
            )
            # Test de connexion
            redis_client.ping()
            logger.info(f"Connexion Redis établie: {REDIS_HOST}:{REDIS_PORT}")
        except Exception as e:
            logger.error(f"Erreur de connexion Redis: {str(e)}")
            # Redis est optionnel, on continue sans cache
            redis_client = None
    return redis_client


def cache_get(key):
    """Récupère une valeur du cache"""
    try:
        client = get_redis_client()
        if client:
            value = client.get(key)
            if value:
                return json.loads(value)
    except Exception as e:
        logger.warning(f"Erreur lors de la récupération du cache: {str(e)}")
    return None


def cache_set(key, value, ttl=REDIS_CACHE_TTL):
    """Stocke une valeur dans le cache"""
    try:
        client = get_redis_client()
        if client:
            client.setex(key, ttl, json.dumps(value, default=str))
            return True
    except Exception as e:
        logger.warning(f"Erreur lors de la mise en cache: {str(e)}")
    return False


def cache_delete(key):
    """Supprime une clé du cache"""
    try:
        client = get_redis_client()
        if client:
            client.delete(key)
            return True
    except Exception as e:
        logger.warning(f"Erreur lors de la suppression du cache: {str(e)}")
    return False


def cache_delete_pattern(pattern):
    """Supprime toutes les clés correspondant au pattern"""
    try:
        client = get_redis_client()
        if client:
            keys = client.keys(pattern)
            if keys:
                client.delete(*keys)
            return True
    except Exception as e:
        logger.warning(f"Erreur lors de la suppression par pattern: {str(e)}")
    return False
