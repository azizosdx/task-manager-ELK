"""
Service de connexion et interaction avec Elasticsearch
"""
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError, RequestError
import logging
from config import ELASTICSEARCH_URL

logger = logging.getLogger(__name__)

# Client Elasticsearch global
es_client = None


def get_elasticsearch_client():
    """Initialise et retourne le client Elasticsearch"""
    global es_client
    if es_client is None:
        try:
            es_client = Elasticsearch(
                [ELASTICSEARCH_URL],
                request_timeout=30,
                max_retries=3,
                retry_on_timeout=True
            )
            # Test de connexion
            if not es_client.ping():
                raise ConnectionError("Impossible de se connecter à Elasticsearch")
            logger.info(f"Connexion Elasticsearch établie: {ELASTICSEARCH_URL}")
        except Exception as e:
            logger.error(f"Erreur de connexion Elasticsearch: {str(e)}")
            raise
    return es_client


def create_index_template():
    """Crée le template d'index pour les logs"""
    try:
        es = get_elasticsearch_client()
        
        # Vérifier si le template existe déjà
        try:
            existing = es.indices.get_index_template(name="logs-template")
            logger.info("Template d'index existe déjà")
            return
        except:
            pass  # Le template n'existe pas, on le crée
        
        # Template pour Elasticsearch 8.x
        template = {
            "index_patterns": ["logs-*"],
            "template": {
                "settings": {
                    "number_of_shards": 1,
                    "number_of_replicas": 1,
                    "index.refresh_interval": "5s"
                },
                "mappings": {
                    "properties": {
                        "@timestamp": {"type": "date"},
                        "timestamp": {"type": "date"},
                        "level": {"type": "keyword"},
                        "service": {"type": "keyword"},
                        "message": {"type": "text"},
                        "log_message": {"type": "text"},
                        "ip": {"type": "ip"},
                        "status_code": {"type": "integer"},
                        "response_time": {"type": "float"},
                        "source_type": {"type": "keyword"}
                    }
                }
            }
        }
        
        # Utiliser l'API put_index_template pour Elasticsearch 8.x
        es.indices.put_index_template(name="logs-template", body=template)
        logger.info("Template d'index créé avec succès")
    except Exception as e:
        logger.warning(f"Erreur lors de la création du template (peut être normal si déjà existant): {str(e)}")


def search_logs(query="", level=None, service=None, date_from=None, date_to=None, 
                page=1, per_page=50):
    """
    Recherche de logs dans Elasticsearch avec pagination
    
    Args:
        query: Terme de recherche texte
        level: Filtre par niveau (INFO, ERROR, WARN, etc.)
        service: Filtre par service
        date_from: Date de début (format ISO)
        date_to: Date de fin (format ISO)
        page: Numéro de page (commence à 1)
        per_page: Nombre de résultats par page
    
    Returns:
        dict: Résultats de la recherche avec pagination
    """
    try:
        es = get_elasticsearch_client()
        
        # Construction de la requête
        must_clauses = []
        
        # Recherche texte
        if query:
            must_clauses.append({
                "multi_match": {
                    "query": query,
                    "fields": ["message", "log_message", "service"],
                    "type": "best_fields",
                    "fuzziness": "AUTO"
                }
            })
        
        # Filtres
        filter_clauses = []
        
        if level:
            filter_clauses.append({"term": {"level": level.upper()}})
        
        if service:
            filter_clauses.append({"term": {"service": service}})
        
        if date_from or date_to:
            date_range = {}
            if date_from:
                date_range["gte"] = date_from
            if date_to:
                date_range["lte"] = date_to
            filter_clauses.append({
                "range": {
                    "@timestamp": date_range
                }
            })
        
        # Construction de la requête complète
        search_body = {
            "query": {
                "bool": {
                    "must": must_clauses if must_clauses else [{"match_all": {}}],
                    "filter": filter_clauses
                }
            },
            "sort": [{"@timestamp": {"order": "desc"}}],
            "from": (page - 1) * per_page,
            "size": per_page
        }
        
        # Exécution de la recherche
        result = es.search(index="logs-*", body=search_body)
        
        # Formatage des résultats
        hits = result["hits"]["hits"]
        total = result["hits"]["total"]["value"]
        
        logs = []
        for hit in hits:
            log = hit["_source"]
            log["_id"] = hit["_id"]
            logs.append(log)
        
        return {
            "logs": logs,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        }
    
    except Exception as e:
        logger.error(f"Erreur lors de la recherche: {str(e)}")
        raise


def get_log_by_id(log_id):
    """Récupère un log par son ID"""
    try:
        es = get_elasticsearch_client()
        result = es.get(index="logs-*", id=log_id)
        log = result["_source"]
        log["_id"] = result["_id"]
        return log
    except Exception as e:
        logger.error(f"Erreur lors de la récupération du log: {str(e)}")
        return None


def get_stats():
    """Récupère les statistiques globales des logs"""
    try:
        es = get_elasticsearch_client()
        
        # Nombre total de logs
        total_logs = es.count(index="logs-*")["count"]
        
        # Logs du jour
        from datetime import datetime, timedelta
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_logs = es.count(
            index="logs-*",
            body={
                "query": {
                    "range": {
                        "@timestamp": {
                            "gte": today_start.isoformat()
                        }
                    }
                }
            }
        )["count"]
        
        # Logs ERROR
        error_logs = es.count(
            index="logs-*",
            body={
                "query": {
                    "term": {"level": "ERROR"}
                }
            }
        )["count"]
        
        # Distribution par niveau
        agg_result = es.search(
            index="logs-*",
            body={
                "size": 0,
                "aggs": {
                    "levels": {
                        "terms": {
                            "field": "level",
                            "size": 10
                        }
                    },
                    "services": {
                        "terms": {
                            "field": "service",
                            "size": 10
                        }
                    }
                }
            }
        )
        
        levels_dist = {bucket["key"]: bucket["doc_count"] 
                      for bucket in agg_result["aggregations"]["levels"]["buckets"]}
        services_dist = {bucket["key"]: bucket["doc_count"] 
                        for bucket in agg_result["aggregations"]["services"]["buckets"]}
        
        return {
            "total_logs": total_logs,
            "today_logs": today_logs,
            "error_logs": error_logs,
            "levels_distribution": levels_dist,
            "services_distribution": services_dist
        }
    
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des stats: {str(e)}")
        return {
            "total_logs": 0,
            "today_logs": 0,
            "error_logs": 0,
            "levels_distribution": {},
            "services_distribution": {}
        }
