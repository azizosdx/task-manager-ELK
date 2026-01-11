# Application de Monitoring et d'Analyse de Logs avec Stack ELK, NoSQL et Interface Web

## 📋 Description

Application Web SaaS complète pour la surveillance et l'analyse de logs serveur, applicatifs, base de données et performances. Le projet utilise la stack ELK (Elasticsearch, Logstash, Kibana) combinée à MongoDB et Redis dans une architecture microservices conteneurisée.

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Nginx     │────▶│  Flask App   │────▶│ Elasticsearch│
│  (Port 80)  │     │  (Port 5000)│     │  (Port 9200)│
└─────────────┘     └──────────────┘     └─────────────┘
                           │                    │
                           ├────────────────────┤
                           │                    │
                    ┌──────▼──────┐      ┌──────▼──────┐
                    │   MongoDB   │      │   Logstash  │
                    │ (Port 27017)│      │  (Port 5044)│
                    └─────────────┘      └─────────────┘
                           │                    │
                    ┌──────▼──────┐      ┌──────▼──────┐
                    │    Redis    │      │    Kibana   │
                    │ (Port 6379) │      │  (Port 5601)│
                    └─────────────┘      └─────────────┘
```

## 🛠️ Stack Technique

### Backend
- **Flask 3.x** - Framework web Python
- **Gunicorn** - Serveur WSGI de production
- **Elasticsearch 8.11.0** - Moteur de recherche et d'analyse
- **Logstash 8.11.0** - Pipeline de traitement de données
- **Kibana 8.11.0** - Interface de visualisation
- **MongoDB 7.0** - Base de données NoSQL pour métadonnées
- **Redis 7.2** - Cache et gestion de sessions

### Frontend
- **HTML5, CSS3, JavaScript** - Technologies web standards
- **Bootstrap 5.3.2** - Framework CSS responsive
- **Chart.js 4.4.0** - Bibliothèque de graphiques
- **Bootstrap Icons** - Icônes

### Infrastructure
- **Docker 24.x** - Conteneurisation
- **Docker Compose 2.x** - Orchestration
- **Nginx** - Reverse proxy (optionnel)

## 📁 Structure du Projet

```
Projet/
├── backend/                    # Application Flask
│   ├── app.py                 # Application principale
│   ├── config.py              # Configuration
│   ├── Dockerfile             # Image Docker Flask
│   ├── requirements.txt       # Dépendances Python
│   ├── services/              # Services métier
│   │   ├── elasticsearch_service.py
│   │   ├── redis_service.py
│   │   ├── metadata.py
│   │   ├── validator.py
│   │   └── logstash_trigger.py
│   ├── templates/             # Templates HTML
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── upload.html
│   │   ├── search.html
│   │   └── results.html
│   ├── static/                # Fichiers statiques
│   ├── uploads/               # Fichiers uploadés
│   └── logstash_watch/        # Dossier surveillé par Logstash
├── logstash/
│   ├── pipelines/             # Pipelines Logstash
│   │   ├── csv-pipeline.conf
│   │   ├── json-pipeline.conf
│   │   └── txt-pipeline.conf
│   └── config/
│       └── pipelines.yml
├── elasticsearch/
│   └── index-template.json    # Template d'index
├── nginx/
│   └── nginx.conf             # Configuration Nginx
├── scripts/
│   └── generate_fake_logs.py  # Générateur de logs de test
├── docker-compose.yml          # Orchestration Docker
├── .env.example               # Exemple de variables d'environnement
└── README.md                  # Documentation
```

## 🚀 Installation et Démarrage

### Prérequis

- Docker 24.x ou supérieur
- Docker Compose 2.x ou supérieur
- Au moins 8GB de RAM disponible
- Ports libres : 80, 5000, 5601, 9200, 27017, 6379

### Démarrage Rapide

1. **Cloner le projet** (si applicable)
```bash
cd Projet
```

2. **Configurer les variables d'environnement**
```bash
cp .env.example .env
# Éditer .env si nécessaire
```

3. **Démarrer tous les services**
```bash
docker-compose up -d
```

4. **Vérifier le statut des services**
```bash
docker-compose ps
```

5. **Accéder à l'application**
   - **Interface Web** : http://localhost (ou http://localhost:5000)
   - **Kibana** : http://localhost:5601
   - **Elasticsearch** : http://localhost:9200
   - **API Health Check** : http://localhost:5000/health

### Génération de Logs de Test

Pour générer des fichiers de logs de test :

```bash
cd scripts
python3 generate_fake_logs.py
```

Les fichiers seront créés dans `backend/logstash_watch/` et pourront être :
- Uploadés via l'interface web
- Ou traités automatiquement par Logstash

## 📡 API REST

### Endpoints Disponibles

#### Health Check
```
GET /health
```
Vérifie l'état de santé de l'application et des services.

#### Statistiques
```
GET /api/v1/stats
```
Retourne les statistiques globales :
- Nombre total de logs
- Logs du jour
- Logs ERROR
- Distribution par niveau et service

#### Recherche de Logs
```
GET /api/v1/logs?q=<query>&level=<level>&service=<service>&date_from=<date>&date_to=<date>&page=<page>&per_page=<per_page>
```

Paramètres :
- `q` : Terme de recherche texte
- `level` : Filtre par niveau (ERROR, WARN, INFO, DEBUG)
- `service` : Filtre par service
- `date_from` : Date de début (format ISO)
- `date_to` : Date de fin (format ISO)
- `page` : Numéro de page (défaut: 1)
- `per_page` : Résultats par page (défaut: 50)

#### Détail d'un Log
```
GET /api/v1/logs/<log_id>
```
Retourne les détails complets d'un log spécifique.

#### Liste des Fichiers
```
GET /api/v1/files
```
Liste tous les fichiers uploadés avec leurs métadonnées.

#### Upload de Fichier
```
POST /upload
Content-Type: multipart/form-data

file: <fichier>
```
Upload un fichier de logs (CSV, JSON, TXT, max 100MB).

#### Export CSV
```
GET /export?q=<query>&level=<level>&service=<service>&date_from=<date>&date_to=<date>
```
Exporte les résultats de recherche en CSV.

## 🎨 Fonctionnalités

### 1. Gestion des Fichiers de Logs

- ✅ Interface web d'upload avec drag & drop
- ✅ Barre de progression
- ✅ Validation format et taille (max 100MB)
- ✅ Prévisualisation des 10 premières lignes
- ✅ Sauvegarde dans dossier surveillé par Logstash
- ✅ Injection automatique dans Elasticsearch
- ✅ Stockage des métadonnées dans MongoDB
- ✅ Page listant tous les fichiers (statut, taille, date, nb logs)

### 2. Configuration ELK

#### Elasticsearch
- ✅ Index template `logs-*`
- ✅ Mapping adapté (date, level, service, message, ip, etc.)
- ✅ Création automatique au démarrage

#### Logstash
- ✅ Pipeline CSV avec parsing avancé
- ✅ Pipeline JSON avec normalisation
- ✅ Pipeline TXT avec parsing Grok
- ✅ Filtres : csv, json, date, mutate, grok
- ✅ Gestion des erreurs de parsing

#### Kibana
- 📊 Création de visualisations (voir section Kibana)
- 📊 Dashboard SaaS
- 📊 Export du dashboard en JSON

### 3. Interface Web

#### Dashboard
- ✅ Nombre total de logs
- ✅ Logs du jour
- ✅ Logs ERROR
- ✅ Fichiers uploadés
- ✅ Graphiques Chart.js (distribution par niveau et service)
- ✅ Tableau des logs récents

#### Page Upload
- ✅ Drag & Drop
- ✅ Barre de progression
- ✅ Validation en temps réel
- ✅ Prévisualisation
- ✅ Liste des fichiers uploadés

#### Page Recherche
- ✅ Recherche texte libre
- ✅ Filtres : niveau, service, date
- ✅ Résultats paginés (50 logs/page)
- ✅ Tri par colonne
- ✅ Détails d'un log (modal)
- ✅ Export CSV

#### Design
- ✅ Responsive (desktop + mobile)
- ✅ Bootstrap 5
- ✅ Interface moderne et intuitive

### 4. Backend API Flask

- ✅ Toutes les routes API implémentées
- ✅ Connexions Elasticsearch, MongoDB, Redis
- ✅ Gestion des erreurs
- ✅ Logging applicatif structuré
- ✅ Cache Redis pour les recherches
- ✅ Health checks

### 5. Docker & Déploiement

- ✅ docker-compose.yml fonctionnel
- ✅ Dockerfile optimisé pour Flask
- ✅ Healthchecks pour tous les services
- ✅ Volumes persistants
- ✅ Réseau Docker commun
- ✅ Variables d'environnement centralisées

## 📊 Configuration Kibana

### Accès à Kibana

1. Ouvrir http://localhost:5601
2. Kibana est pré-configuré pour se connecter à Elasticsearch

### Création d'un Index Pattern

1. Aller dans **Management > Stack Management > Index Patterns**
2. Créer un index pattern : `logs-*`
3. Sélectionner `@timestamp` comme champ de temps

### Visualisations Recommandées

#### 1. Graphique en Barres - Logs par Niveau
- Type : Vertical Bar
- Métrique : Count
- Bucket : Terms sur `level.keyword`
- Titre : "Distribution des Logs par Niveau"

#### 2. Graphique en Secteurs - Logs par Service
- Type : Pie Chart
- Métrique : Count
- Bucket : Terms sur `service.keyword`
- Titre : "Distribution des Logs par Service"

#### 3. Graphique Temporel - Logs dans le Temps
- Type : Line Chart
- Métrique : Count
- Bucket : Date Histogram sur `@timestamp`
- Titre : "Évolution des Logs dans le Temps"

#### 4. Tableau - Top 10 Services avec Erreurs
- Type : Data Table
- Métrique : Count
- Bucket : Terms sur `service.keyword`
- Filtre : `level.keyword = ERROR`
- Titre : "Top 10 Services avec Erreurs"

### Création du Dashboard

1. Aller dans **Dashboard > Create Dashboard**
2. Ajouter les visualisations créées
3. Organiser et redimensionner les widgets
4. Sauvegarder le dashboard : "SaaS Logs Dashboard"
5. Exporter en JSON : **Management > Saved Objects > Export**

### Dashboard JSON Export

Le dashboard exporté peut être importé via :
**Management > Saved Objects > Import**

## 🔧 Configuration Avancée

### Variables d'Environnement

Éditer `.env` pour personnaliser :

```env
# Elasticsearch
ELASTICSEARCH_HOST=elasticsearch
ELASTICSEARCH_PORT=9200

# MongoDB
MONGO_USERNAME=admin
MONGO_PASSWORD=admin123
MONGO_DATABASE=logsdb

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=redis123

# Flask
FLASK_ENV=production
MAX_CONTENT_LENGTH=104857600  # 100MB
```

### Volumes Docker

Les données sont persistées dans des volumes Docker :
- `es_data` : Données Elasticsearch
- `mongo_data` : Données MongoDB
- `redis_data` : Données Redis
- `logstash_data` : Données Logstash (sincedb)

### Logs et Monitoring

Voir les logs des services :
```bash
docker-compose logs -f webapp
docker-compose logs -f elasticsearch
docker-compose logs -f logstash
```

## 🧪 Tests

### Test de l'API

```bash
# Health check
curl http://localhost:5000/health

# Statistiques
curl http://localhost:5000/api/v1/stats

# Recherche
curl "http://localhost:5000/api/v1/logs?q=error&level=ERROR"

# Liste des fichiers
curl http://localhost:5000/api/v1/files
```

### Test d'Upload

```bash
curl -X POST -F "file=@backend/logstash_watch/test_logs.csv" \
  http://localhost:5000/upload
```

## 🐛 Dépannage

### Elasticsearch ne démarre pas

- Vérifier la mémoire disponible (minimum 2GB)
- Vérifier les logs : `docker-compose logs elasticsearch`
- Augmenter la mémoire dans docker-compose.yml si nécessaire

### Logstash ne traite pas les fichiers

- Vérifier que les fichiers sont dans `backend/logstash_watch/`
- Vérifier les logs : `docker-compose logs logstash`
- Vérifier la configuration des pipelines

### MongoDB connexion refusée

- Vérifier les credentials dans `.env`
- Vérifier les logs : `docker-compose logs mongodb`
- Vérifier que le service est healthy : `docker-compose ps`

### Redis cache ne fonctionne pas

- Redis est optionnel, l'application fonctionne sans
- Vérifier les logs : `docker-compose logs redis`
- Vérifier le mot de passe dans `.env`

### Aucune donnée dans Kibana

**Problème** : Kibana s'ouvre mais ne montre aucune donnée.

**Solutions** :

1. **Vérifier que les données sont dans Elasticsearch** :
```bash
# Compter les documents
curl http://localhost:9200/logs-*/_count

# Voir les index
curl http://localhost:9200/_cat/indices?v
```

2. **Créer l'index pattern dans Kibana** (OBLIGATOIRE) :
   - Ouvrir http://localhost:5601
   - Aller dans **Management > Stack Management > Index Patterns**
   - Cliquer sur **Create index pattern**
   - Entrer : `logs-*`
   - Cliquer sur **Next step**
   - Sélectionner `@timestamp` comme champ de temps
   - Cliquer sur **Create index pattern**

3. **Vérifier que Logstash traite les fichiers** :
```bash
# Voir les logs de Logstash
docker-compose logs -f logstash

# Vous devriez voir des messages de traitement
```

4. **Utiliser le script de diagnostic** :
```bash
./scripts/diagnostic.sh
```

5. **Si aucun document dans Elasticsearch** :
   - Uploader un fichier via l'interface : http://localhost:5000/upload-page
   - Attendre 10-30 secondes
   - Vérifier à nouveau avec `curl http://localhost:9200/logs-*/_count`

**Note importante** : Kibana nécessite la création manuelle de l'index pattern la première fois. C'est une étape obligatoire pour voir les données.

## 📝 Format des Logs

### Format CSV

```csv
timestamp,level,service,message,ip,status_code,response_time
2025-01-23 10:30:00,INFO,web-server,User login successful,192.168.1.10,200,45.2
```

### Format JSON

```json
{
  "timestamp": "2025-01-23T10:30:00",
  "level": "ERROR",
  "service": "database",
  "message": "Connection timeout",
  "ip": "192.168.1.10",
  "status_code": 500,
  "response_time": 5000.0
}
```

### Format TXT

```
2025-01-23T10:30:00 [ERROR] database: Connection timeout (IP: 192.168.1.10)
```

## 🎯 Fonctionnalités Bonus

- ✅ Cache Redis pour les recherches
- ✅ Dashboard Kibana intégré (via iframe possible)
- ✅ Logs applicatifs structurés
- ✅ Health checks pour tous les services
- ✅ Export CSV des résultats
- ✅ Interface responsive

## 📚 Ressources

- [Documentation Elasticsearch](https://www.elastic.co/guide/en/elasticsearch/reference/8.11/index.html)
- [Documentation Logstash](https://www.elastic.co/guide/en/logstash/8.11/index.html)
- [Documentation Kibana](https://www.elastic.co/guide/en/kibana/8.11/index.html)
- [Documentation Flask](https://flask.palletsprojects.com/)
- [Documentation Docker Compose](https://docs.docker.com/compose/)

## 👥 Auteur

Projet développé dans le cadre d'un mini-projet DevOps/Full-Stack.

## 📄 Licence

Ce projet est fourni à des fins éducatives.

---

**Note** : Ce projet est conçu pour un environnement de développement/test. Pour la production, considérez :
- Activation de la sécurité Elasticsearch (X-Pack)
- Configuration HTTPS
- Authentification utilisateur
- Monitoring avancé
- Backup automatique
- Scaling horizontal
