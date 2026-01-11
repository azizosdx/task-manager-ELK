"""
Configuration centralisée de l'application
"""
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Flask Configuration
FLASK_ENV = os.getenv('FLASK_ENV', 'production')
# Normaliser les chemins (supprimer les slashes finaux s'ils existent)
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads').rstrip('/')
LOGSTASH_FOLDER = os.getenv('LOGSTASH_FOLDER', 'logstash_watch').rstrip('/')
MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 104857600))  # 100MB

# Elasticsearch Configuration
ELASTICSEARCH_HOST = os.getenv('ELASTICSEARCH_HOST', 'localhost')
ELASTICSEARCH_PORT = int(os.getenv('ELASTICSEARCH_PORT', 9200))
ELASTICSEARCH_URL = f"http://{ELASTICSEARCH_HOST}:{ELASTICSEARCH_PORT}"

# MongoDB Configuration
MONGO_USERNAME = os.getenv('MONGO_USERNAME', 'admin')
MONGO_PASSWORD = os.getenv('MONGO_PASSWORD', 'admin123')
MONGO_DATABASE = os.getenv('MONGO_DATABASE', 'logsdb')
MONGO_URI = os.getenv(
    'MONGO_URI',
    f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@mongodb:27017/{MONGO_DATABASE}?authSource=admin"
)

# Redis Configuration
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', 'redis123')
REDIS_CACHE_TTL = int(os.getenv('REDIS_CACHE_TTL', 3600))  # 1 heure

# Créer les dossiers s'ils n'existent pas
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOGSTASH_FOLDER, exist_ok=True)
