"""
Application Flask principale - API REST pour le monitoring de logs
"""
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import logging
import json
from datetime import datetime
import csv
import io

from config import *
from services.validator import validate_file
from services.metadata import save_metadata, list_metadata, get_file_count, update_metadata_status
from services.logstash_trigger import move_to_logstash
from services.elasticsearch_service import (
    get_elasticsearch_client, search_logs, get_log_by_id, get_stats, create_index_template
)
from services.redis_service import cache_get, cache_set, cache_delete_pattern
from services.task_service import (
    create_task, get_task, update_task, delete_task, list_tasks, get_task_stats
)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialisation Flask
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
CORS(app)

# Initialisation des services au démarrage
def init_services():
    """Initialise les services au démarrage"""
    try:
        # Créer le template Elasticsearch
        create_index_template()
        logger.info("Services initialisés avec succès")
    except Exception as e:
        logger.warning(f"Erreur lors de l'initialisation: {str(e)}")

# Appeler l'initialisation au chargement du module
init_services()


# ==================== ROUTES API ====================

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        es = get_elasticsearch_client()
        es_ok = es.ping()
        return jsonify({
            "status": "healthy" if es_ok else "degraded",
            "elasticsearch": "ok" if es_ok else "error",
            "timestamp": datetime.utcnow().isoformat()
        }), 200 if es_ok else 503
    except:
        return jsonify({"status": "unhealthy"}), 503


@app.route('/api/v1/stats', methods=['GET'])
def api_stats():
    """Récupère les statistiques globales"""
    try:
        # Vérifier le cache Redis
        cache_key = "stats:global"
        cached = cache_get(cache_key)
        if cached:
            return jsonify(cached)
        
        # Récupérer les stats depuis Elasticsearch
        stats = get_stats()
        
        # Ajouter le nombre de fichiers
        stats["files_uploaded"] = get_file_count()
        
        # Mettre en cache
        cache_set(cache_key, stats, ttl=300)  # 5 minutes
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Erreur stats: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/logs', methods=['GET'])
def api_logs():
    """Récupère les logs avec pagination et filtres"""
    try:
        # Paramètres de requête
        query = request.args.get('q', '')
        level = request.args.get('level', None)
        service = request.args.get('service', None)
        date_from = request.args.get('date_from', None)
        date_to = request.args.get('date_to', None)
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        
        # Clé de cache
        cache_key = f"logs:search:{query}:{level}:{service}:{date_from}:{date_to}:{page}:{per_page}"
        cached = cache_get(cache_key)
        if cached:
            return jsonify(cached)
        
        # Recherche dans Elasticsearch
        result = search_logs(
            query=query,
            level=level,
            service=service,
            date_from=date_from,
            date_to=date_to,
            page=page,
            per_page=per_page
        )
        
        # Mettre en cache
        cache_set(cache_key, result, ttl=60)  # 1 minute
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Erreur recherche logs: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/logs/<log_id>', methods=['GET'])
def api_log_detail(log_id):
    """Récupère un log spécifique par son ID"""
    try:
        cache_key = f"log:{log_id}"
        cached = cache_get(cache_key)
        if cached:
            return jsonify(cached)
        
        log = get_log_by_id(log_id)
        if log:
            cache_set(cache_key, log, ttl=3600)  # 1 heure
            return jsonify(log)
        else:
            return jsonify({"error": "Log non trouvé"}), 404
    except Exception as e:
        logger.error(f"Erreur récupération log: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/files', methods=['GET'])
def api_files():
    """Liste tous les fichiers uploadés"""
    try:
        files = list_metadata()
        return jsonify({"files": files, "total": len(files)})
    except Exception as e:
        logger.error(f"Erreur liste fichiers: {str(e)}")
        return jsonify({"error": str(e)}), 500


# ==================== API TÂCHES ====================

@app.route('/api/v1/tasks', methods=['GET'])
def api_tasks_list():
    """Liste les tâches avec filtres et pagination"""
    try:
        status = request.args.get('status', None)
        priority = request.args.get('priority', None)
        assignee = request.args.get('assignee', None)
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        
        result = list_tasks(
            status=status,
            priority=priority,
            assignee=assignee,
            page=page,
            per_page=per_page
        )
        return jsonify(result)
    except Exception as e:
        logger.error(f"Erreur liste tâches: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/tasks', methods=['POST'])
def api_task_create():
    """Crée une nouvelle tâche"""
    try:
        data = request.get_json()
        if not data or 'title' not in data:
            return jsonify({"error": "Le titre est obligatoire"}), 400
        
        task_id = create_task(data)
        if task_id:
            return jsonify({"message": "Tâche créée", "task_id": task_id}), 201
        else:
            return jsonify({"error": "Erreur lors de la création"}), 500
    except Exception as e:
        logger.error(f"Erreur création tâche: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/tasks/<task_id>', methods=['GET'])
def api_task_get(task_id):
    """Récupère une tâche par son ID"""
    try:
        task = get_task(task_id)
        if task:
            return jsonify(task)
        else:
            return jsonify({"error": "Tâche non trouvée"}), 404
    except Exception as e:
        logger.error(f"Erreur récupération tâche: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/tasks/<task_id>', methods=['PUT'])
def api_task_update(task_id):
    """Met à jour une tâche"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Données manquantes"}), 400
        
        success = update_task(task_id, data)
        if success:
            task = get_task(task_id)
            return jsonify({"message": "Tâche mise à jour", "task": task})
        else:
            return jsonify({"error": "Tâche non trouvée ou erreur de mise à jour"}), 404
    except Exception as e:
        logger.error(f"Erreur mise à jour tâche: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/tasks/<task_id>', methods=['DELETE'])
def api_task_delete(task_id):
    """Supprime une tâche"""
    try:
        success = delete_task(task_id)
        if success:
            return jsonify({"message": "Tâche supprimée"}), 200
        else:
            return jsonify({"error": "Tâche non trouvée"}), 404
    except Exception as e:
        logger.error(f"Erreur suppression tâche: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/v1/tasks/stats', methods=['GET'])
def api_task_stats():
    """Récupère les statistiques des tâches"""
    try:
        stats = get_task_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Erreur stats tâches: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/upload', methods=['POST'])
def upload():
    """Upload d'un fichier de logs"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "Aucun fichier envoyé"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "Nom de fichier vide"}), 400
        
        filename = secure_filename(file.filename)
        extension = filename.split(".")[-1].lower()
        
        # Validation du format
        if extension not in ['csv', 'json', 'txt']:
            return jsonify({"error": "Format non supporté. Formats acceptés: CSV, JSON, TXT"}), 400
        
        # Validation du fichier
        valid, preview_or_error = validate_file(file, extension)
        if not valid:
            return jsonify({"error": preview_or_error}), 400
        
        # Sauvegarde du fichier
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.seek(0)
        file.save(save_path)
        
        # Déplacement vers Logstash
        ls_path = move_to_logstash(filename)
        
        # Sauvegarde des métadonnées
        file_id = save_metadata(filename, extension, preview_or_error, save_path)
        
        # Invalider le cache
        cache_delete_pattern("stats:*")
        cache_delete_pattern("logs:*")
        
        logger.info(f"Fichier uploadé: {filename}")
        
        return jsonify({
            "message": "Upload réussi",
            "file_id": file_id,
            "filename": filename,
            "preview": preview_or_error,
            "logstash_location": ls_path
        }), 201
    
    except Exception as e:
        logger.error(f"Erreur upload: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/search', methods=['GET'])
def search():
    """Route de recherche (redirige vers la page de recherche)"""
    return render_template('search.html')


@app.route('/export', methods=['GET'])
def export_csv():
    """Exporte les résultats de recherche en CSV"""
    try:
        # Récupérer les paramètres de recherche
        query = request.args.get('q', '')
        level = request.args.get('level', None)
        service = request.args.get('service', None)
        date_from = request.args.get('date_from', None)
        date_to = request.args.get('date_to', None)
        
        # Recherche (sans limite pour l'export)
        result = search_logs(
            query=query,
            level=level,
            service=service,
            date_from=date_from,
            date_to=date_to,
            page=1,
            per_page=10000  # Limite pour l'export
        )
        
        # Création du CSV en mémoire
        output = io.StringIO()
        writer = csv.writer(output)
        
        # En-têtes
        writer.writerow(['Timestamp', 'Level', 'Service', 'Message', 'IP', 'Status Code', 'Response Time'])
        
        # Données
        for log in result['logs']:
            writer.writerow([
                log.get('@timestamp', log.get('timestamp', '')),
                log.get('level', ''),
                log.get('service', ''),
                log.get('message', log.get('log_message', '')),
                log.get('ip', ''),
                log.get('status_code', ''),
                log.get('response_time', '')
            ])
        
        # Préparer la réponse
        output.seek(0)
        filename = f"logs_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.error(f"Erreur export: {str(e)}")
        return jsonify({"error": str(e)}), 500


# ==================== ROUTES FRONTEND ====================

@app.route('/')
def index():
    """Page d'accueil - Dashboard"""
    return render_template('dashboard.html')


@app.route('/upload-page')
def upload_page():
    """Page d'upload"""
    return render_template('upload.html')


@app.route('/results')
def results():
    """Page de résultats"""
    return render_template('results.html')


@app.route('/tasks')
def tasks_page():
    """Page de gestion des tâches"""
    return render_template('tasks.html')


@app.route('/tasks/in-progress')
def tasks_in_progress_page():
    """Page des tâches en cours"""
    return render_template('tasks-in-progress.html')


@app.route('/tasks/completed')
def tasks_completed_page():
    """Page des tâches terminées"""
    return render_template('tasks-completed.html')


# ==================== GESTION D'ERREURS ====================

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({"error": "Fichier trop volumineux (max 100MB)"}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint non trouvé"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Erreur interne du serveur"}), 500


if __name__ == "__main__":
    # Initialisation des services
    try:
        create_index_template()
    except Exception as e:
        logger.warning(f"Template non créé: {str(e)}")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
