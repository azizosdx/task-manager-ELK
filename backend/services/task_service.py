"""
Service de gestion des tâches dans MongoDB
"""
from pymongo import MongoClient
from config import MONGO_URI, MONGO_DATABASE
from datetime import datetime
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Client MongoDB
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[MONGO_DATABASE].tasks
    # Test de connexion
    client.admin.command('ping')
    logger.info("Connexion MongoDB établie pour les tâches")
except Exception as e:
    logger.error(f"Erreur de connexion MongoDB: {str(e)}")
    db = None


def create_task(task_data: Dict) -> Optional[str]:
    """
    Crée une nouvelle tâche
    
    Args:
        task_data: Dictionnaire contenant les données de la tâche
    
    Returns:
        ID de la tâche créée ou None en cas d'erreur
    """
    if db is None:
        logger.warning("MongoDB non disponible")
        return None
    
    try:
        # Ajouter les timestamps
        task_data['created_at'] = datetime.utcnow()
        task_data['updated_at'] = datetime.utcnow()
        
        # Valeurs par défaut
        task_data.setdefault('status', 'todo')
        task_data.setdefault('priority', 'medium')
        task_data.setdefault('progress', 0)
        task_data.setdefault('tags', [])
        
        result = db.insert_one(task_data)
        logger.info(f"Tâche créée: {result.inserted_id}")
        return str(result.inserted_id)
    except Exception as e:
        logger.error(f"Erreur lors de la création de la tâche: {str(e)}")
        return None


def get_task(task_id: str) -> Optional[Dict]:
    """
    Récupère une tâche par son ID
    
    Args:
        task_id: ID de la tâche
    
    Returns:
        Dictionnaire de la tâche ou None
    """
    if db is None:
        return None
    
    try:
        from bson import ObjectId
        task = db.find_one({"_id": ObjectId(task_id)})
        if task:
            task['_id'] = str(task['_id'])
            # Convertir les dates en ISO string
            for field in ['created_at', 'updated_at', 'due_date', 'completed_at']:
                if field in task and isinstance(task[field], datetime):
                    task[field] = task[field].isoformat()
        return task
    except Exception as e:
        logger.error(f"Erreur lors de la récupération de la tâche: {str(e)}")
        return None


def update_task(task_id: str, update_data: Dict) -> bool:
    """
    Met à jour une tâche
    
    Args:
        task_id: ID de la tâche
        update_data: Dictionnaire avec les champs à mettre à jour
    
    Returns:
        True si succès, False sinon
    """
    if db is None:
        return False
    
    try:
        from bson import ObjectId
        
        # Ajouter updated_at
        update_data['updated_at'] = datetime.utcnow()
        
        # Si le statut passe à "completed", ajouter completed_at
        if update_data.get('status') == 'completed' and 'completed_at' not in update_data:
            update_data['completed_at'] = datetime.utcnow()
            update_data['progress'] = 100
        
        # Si le statut passe de "completed" à autre chose, supprimer completed_at
        task = db.find_one({"_id": ObjectId(task_id)})
        if task and task.get('status') == 'completed' and update_data.get('status') != 'completed':
            update_data['completed_at'] = None
        
        result = db.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    except Exception as e:
        logger.error(f"Erreur lors de la mise à jour de la tâche: {str(e)}")
        return False


def delete_task(task_id: str) -> bool:
    """
    Supprime une tâche
    
    Args:
        task_id: ID de la tâche
    
    Returns:
        True si succès, False sinon
    """
    if db is None:
        return False
    
    try:
        from bson import ObjectId
        result = db.delete_one({"_id": ObjectId(task_id)})
        return result.deleted_count > 0
    except Exception as e:
        logger.error(f"Erreur lors de la suppression de la tâche: {str(e)}")
        return False


def list_tasks(status: Optional[str] = None, priority: Optional[str] = None, 
                assignee: Optional[str] = None, page: int = 1, per_page: int = 50) -> Dict:
    """
    Liste les tâches avec filtres et pagination
    
    Args:
        status: Filtre par statut (todo, in_progress, completed, cancelled)
        priority: Filtre par priorité
        assignee: Filtre par assigné
        page: Numéro de page (commence à 1)
        per_page: Nombre de résultats par page
    
    Returns:
        Dictionnaire avec les tâches et les métadonnées de pagination
    """
    if db is None:
        return {"tasks": [], "total": 0, "page": page, "per_page": per_page, "total_pages": 0}
    
    try:
        # Construction du filtre
        filter_query = {}
        if status:
            filter_query['status'] = status
        if priority:
            filter_query['priority'] = priority
        if assignee:
            filter_query['assignee'] = assignee
        
        # Compter le total
        total = db.count_documents(filter_query)
        
        # Récupérer les tâches avec pagination
        skip = (page - 1) * per_page
        tasks = list(db.find(filter_query).sort("created_at", -1).skip(skip).limit(per_page))
        
        # Convertir les ObjectId en string et les dates en ISO
        for task in tasks:
            task['_id'] = str(task['_id'])
            for field in ['created_at', 'updated_at', 'due_date', 'completed_at']:
                if field in task and isinstance(task[field], datetime):
                    task[field] = task[field].isoformat()
        
        total_pages = (total + per_page - 1) // per_page
        
        return {
            "tasks": tasks,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages
        }
    except Exception as e:
        logger.error(f"Erreur lors de la liste des tâches: {str(e)}")
        return {"tasks": [], "total": 0, "page": page, "per_page": per_page, "total_pages": 0}


def get_task_stats() -> Dict:
    """
    Récupère les statistiques des tâches
    
    Returns:
        Dictionnaire avec les statistiques
    """
    if db is None:
        return {
            "total": 0,
            "todo": 0,
            "in_progress": 0,
            "completed": 0,
            "cancelled": 0
        }
    
    try:
        stats = {
            "total": db.count_documents({}),
            "todo": db.count_documents({"status": "todo"}),
            "in_progress": db.count_documents({"status": "in_progress"}),
            "completed": db.count_documents({"status": "completed"}),
            "cancelled": db.count_documents({"status": "cancelled"})
        }
        return stats
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des stats: {str(e)}")
        return {
            "total": 0,
            "todo": 0,
            "in_progress": 0,
            "completed": 0,
            "cancelled": 0
        }
