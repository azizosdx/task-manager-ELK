# Guide de Démarrage Rapide

## 🚀 Démarrage en 5 minutes

### 1. Prérequis
- Docker et Docker Compose installés
- Au moins 8GB de RAM disponible

### 2. Démarrer l'application

```bash
# Cloner/naviguer vers le projet
cd Projet

# Démarrer tous les services
docker-compose up -d

# Attendre que tous les services soient prêts (environ 2-3 minutes)
docker-compose ps
```

### 3. Vérifier que tout fonctionne

```bash
# Health check
curl http://localhost:5000/health

# Vérifier Elasticsearch
curl http://localhost:9200/_cluster/health

# Vérifier Kibana
curl http://localhost:5601/api/status
```

### 4. Accéder à l'interface

- **Interface Web** : http://localhost:5000
- **Kibana** : http://localhost:5601

### 5. Générer des logs de test

```bash
cd scripts
python3 generate_fake_logs.py
```

Les fichiers seront créés dans `backend/logstash_watch/`

### 6. Uploader un fichier

1. Aller sur http://localhost:5000/upload-page
2. Glisser-déposer un fichier CSV/JSON/TXT
3. Cliquer sur "Uploader"

### 7. Visualiser les logs

1. Aller sur http://localhost:5000 (Dashboard)
2. Ou utiliser la page Recherche : http://localhost:5000/search

## 📊 Configuration Kibana (Première fois)

1. Ouvrir http://localhost:5601
2. Aller dans **Management > Stack Management > Index Patterns**
3. Créer un index pattern : `logs-*`
4. Sélectionner `@timestamp` comme champ de temps
5. Créer des visualisations et un dashboard

## 🛑 Arrêter l'application

```bash
docker-compose down
```

Pour supprimer aussi les données :

```bash
docker-compose down -v
```

## ⚠️ Problèmes courants

### Elasticsearch ne démarre pas
```bash
# Vérifier les logs
docker-compose logs elasticsearch

# Augmenter la mémoire si nécessaire
# Éditer docker-compose.yml et modifier ES_JAVA_OPTS
```

### Port déjà utilisé
```bash
# Vérifier quel processus utilise le port
sudo lsof -i :5000
sudo lsof -i :9200

# Arrêter le processus ou changer le port dans docker-compose.yml
```

### Logs ne s'affichent pas
1. Vérifier que Logstash traite les fichiers : `docker-compose logs logstash`
2. Vérifier qu'Elasticsearch contient des données : `curl http://localhost:9200/logs-*/_count`
3. Vérifier l'index pattern dans Kibana

## 📚 Documentation complète

Voir [README.md](README.md) pour la documentation complète.
