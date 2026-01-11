#!/usr/bin/env python3
"""
Script pour générer des tâches d'exemple dans MongoDB
"""
import sys
import os
from datetime import datetime, timedelta

# Ajouter le répertoire backend au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from services.task_service import create_task

def generate_sample_tasks():
    """Génère des tâches d'exemple"""
    
    tasks = [
        {
            "title": "Implémenter l'authentification utilisateur",
            "description": "Ajouter le système de login et signup avec JWT tokens et hashage sécurisé des mots de passe",
            "status": "completed",
            "priority": "high",
            "assignee": "Jean Dupont",
            "due_date": datetime.utcnow() - timedelta(days=5),
            "progress": 100,
            "tags": ["backend", "security"],
            "category": "Développement"
        },
        {
            "title": "Créer le dashboard de monitoring",
            "description": "Développer une interface dashboard avec graphiques Chart.js pour visualiser les logs",
            "status": "in_progress",
            "priority": "high",
            "assignee": "Marie Martin",
            "due_date": datetime.utcnow() + timedelta(days=3),
            "progress": 65,
            "tags": ["frontend", "dashboard"],
            "category": "Développement"
        },
        {
            "title": "Configurer le pipeline CI/CD",
            "description": "Mettre en place GitHub Actions pour les tests automatisés et le déploiement",
            "status": "todo",
            "priority": "medium",
            "assignee": "Pierre Durand",
            "due_date": datetime.utcnow() + timedelta(days=10),
            "progress": 0,
            "tags": ["devops", "ci-cd"],
            "category": "Infrastructure"
        },
        {
            "title": "Rédiger la documentation API",
            "description": "Documenter tous les endpoints REST avec exemples et schémas de réponse",
            "status": "todo",
            "priority": "low",
            "assignee": "Sophie Bernard",
            "due_date": datetime.utcnow() + timedelta(days=15),
            "progress": 0,
            "tags": ["documentation"],
            "category": "Documentation"
        },
        {
            "title": "Optimiser les requêtes de base de données",
            "description": "Analyser et optimiser les requêtes SQL lentes identifiées dans les logs de performance",
            "status": "in_progress",
            "priority": "high",
            "assignee": "Luc Moreau",
            "due_date": datetime.utcnow() + timedelta(days=2),
            "progress": 40,
            "tags": ["database", "optimization"],
            "category": "Performance"
        },
        {
            "title": "Ajouter les tests unitaires",
            "description": "Couvrir les services critiques avec des tests unitaires (couverture > 80%)",
            "status": "todo",
            "priority": "medium",
            "assignee": "Alice Petit",
            "due_date": datetime.utcnow() + timedelta(days=7),
            "progress": 0,
            "tags": ["testing", "quality"],
            "category": "Qualité"
        },
        {
            "title": "Intégrer Elasticsearch pour la recherche",
            "description": "Mettre en place Elasticsearch pour améliorer les performances de recherche de logs",
            "status": "completed",
            "priority": "high",
            "assignee": "Thomas Roux",
            "due_date": datetime.utcnow() - timedelta(days=10),
            "progress": 100,
            "tags": ["elasticsearch", "search"],
            "category": "Infrastructure"
        },
        {
            "title": "Mettre à jour les dépendances",
            "description": "Mettre à jour toutes les dépendances npm et pip vers leurs dernières versions stables",
            "status": "in_progress",
            "priority": "low",
            "assignee": "Julie Lefebvre",
            "due_date": datetime.utcnow() + timedelta(days=5),
            "progress": 30,
            "tags": ["maintenance"],
            "category": "Maintenance"
        }
    ]
    
    created_count = 0
    for task_data in tasks:
        task_id = create_task(task_data)
        if task_id:
            created_count += 1
            print(f"✓ Tâche créée: {task_data['title']} (ID: {task_id})")
        else:
            print(f"✗ Erreur lors de la création: {task_data['title']}")
    
    print(f"\n{created_count}/{len(tasks)} tâches créées avec succès")

if __name__ == "__main__":
    print("Génération de tâches d'exemple...\n")
    generate_sample_tasks()
