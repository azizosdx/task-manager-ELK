"""
Modèle de données pour les tâches
"""
from datetime import datetime
from enum import Enum
from typing import Optional

class TaskStatus(Enum):
    """Statuts possibles d'une tâche"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskPriority(Enum):
    """Priorités possibles d'une tâche"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

# Structure d'une tâche
TASK_SCHEMA = {
    "title": str,           # Titre de la tâche
    "description": str,     # Description détaillée
    "status": str,          # Statut: todo, in_progress, completed, cancelled
    "priority": str,        # Priorité: low, medium, high, urgent
    "assignee": str,        # Personne assignée
    "due_date": datetime,   # Date d'échéance
    "created_at": datetime, # Date de création
    "updated_at": datetime, # Date de mise à jour
    "completed_at": datetime, # Date de completion (optionnel)
    "tags": list,           # Liste de tags
    "category": str,        # Catégorie
    "estimated_hours": float, # Heures estimées
    "actual_hours": float,  # Heures réelles
    "progress": int,        # Progression en pourcentage (0-100)
}
