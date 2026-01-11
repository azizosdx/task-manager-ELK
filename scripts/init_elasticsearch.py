#!/usr/bin/env python3
"""
Script d'initialisation pour créer le template d'index Elasticsearch
"""
import requests
import json
import sys
import os

ELASTICSEARCH_URL = os.getenv('ELASTICSEARCH_URL', 'http://localhost:9200')
TEMPLATE_FILE = os.path.join(os.path.dirname(__file__), '../elasticsearch/index-template.json')


def create_index_template():
    """Crée le template d'index dans Elasticsearch"""
    try:
        # Lire le template
        with open(TEMPLATE_FILE, 'r') as f:
            template = json.load(f)
        
        # Créer le template via l'API
        url = f"{ELASTICSEARCH_URL}/_index_template/logs-template"
        response = requests.put(url, json=template)
        
        if response.status_code in [200, 201]:
            print("✓ Template d'index créé avec succès")
            return True
        else:
            print(f"✗ Erreur lors de la création du template: {response.status_code}")
            print(response.text)
            return False
    
    except FileNotFoundError:
        print(f"✗ Fichier template non trouvé: {TEMPLATE_FILE}")
        return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Impossible de se connecter à Elasticsearch: {ELASTICSEARCH_URL}")
        print("  Assurez-vous qu'Elasticsearch est démarré")
        return False
    except Exception as e:
        print(f"✗ Erreur: {str(e)}")
        return False


def check_elasticsearch():
    """Vérifie que Elasticsearch est accessible"""
    try:
        response = requests.get(ELASTICSEARCH_URL)
        if response.status_code == 200:
            print(f"✓ Elasticsearch accessible: {ELASTICSEARCH_URL}")
            return True
        else:
            print(f"✗ Elasticsearch répond avec le code: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Elasticsearch non accessible: {str(e)}")
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("Initialisation du Template Elasticsearch")
    print("=" * 60)
    print()
    
    if not check_elasticsearch():
        sys.exit(1)
    
    if create_index_template():
        print()
        print("✓ Initialisation terminée avec succès")
        sys.exit(0)
    else:
        print()
        print("✗ Échec de l'initialisation")
        sys.exit(1)
