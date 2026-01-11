# Guide de Dépannage - Upload, Dashboard et Kibana

## 🚨 PROBLÈME : Aucune donnée dans Kibana

### Solution Rapide

1. **Vérifier que les données sont dans Elasticsearch** :
```bash
curl http://localhost:9200/logs-*/_count
```

2. **Si le résultat est 0, vérifier Logstash** :
```bash
docker-compose logs -f logstash
```

3. **Créer l'index pattern dans Kibana** :
   - Ouvrir http://localhost:5601
   - Aller dans **Management > Stack Management > Index Patterns**
   - Cliquer sur **Create index pattern**
   - Entrer : `logs-*`
   - Sélectionner `@timestamp` comme champ de temps
   - Cliquer sur **Create index pattern**

4. **Utiliser le script de diagnostic** :
```bash
./scripts/diagnostic.sh
```

### Vérifications étape par étape

#### Étape 1 : Vérifier Elasticsearch
```bash
# Vérifier la santé
curl http://localhost:9200/_cluster/health

# Vérifier les index
curl http://localhost:9200/_cat/indices?v

# Compter les documents
curl http://localhost:9200/logs-*/_count
```

#### Étape 2 : Vérifier Logstash
```bash
# Voir les logs en temps réel
docker-compose logs -f logstash

# Vérifier que Logstash est actif
curl http://localhost:9600/_node/stats
```

#### Étape 3 : Vérifier les fichiers
```bash
# Voir les fichiers dans logstash_watch
ls -la backend/logstash_watch/

# Vérifier depuis le conteneur
docker-compose exec logstash ls -la /usr/share/logstash/data/logstash_watch/
```

#### Étape 4 : Forcer le traitement
Si Logstash ne traite pas les fichiers :

```bash
# Arrêter Logstash
docker-compose stop logstash

# Supprimer le sincedb (force le retraitement)
docker-compose exec logstash rm -f /usr/share/logstash/data/sincedb_*

# Redémarrer Logstash
docker-compose start logstash

# Voir les logs
docker-compose logs -f logstash
```

---

# Guide de Dépannage - Upload et Dashboard

## 🔍 Problème : Les logs n'apparaissent pas dans le dashboard après upload

### Vérifications à faire :

#### 1. Vérifier que Logstash traite les fichiers

```bash
# Voir les logs de Logstash
docker-compose logs -f logstash

# Vous devriez voir des messages indiquant le traitement des fichiers
```

#### 2. Vérifier qu'Elasticsearch contient des données

```bash
# Vérifier les index créés
curl http://localhost:9200/_cat/indices?v

# Compter les logs dans Elasticsearch
curl http://localhost:9200/logs-*/_count
```

#### 3. Vérifier que les fichiers sont bien copiés

```bash
# Vérifier les fichiers dans le dossier surveillé par Logstash
docker-compose exec webapp ls -la /app/logstash_watch/

# Ou depuis l'hôte
ls -la backend/logstash_watch/
```

#### 4. Vérifier la connexion Elasticsearch depuis l'application

```bash
# Health check
curl http://localhost:5000/health

# Statistiques
curl http://localhost:5000/api/v1/stats
```

### Solutions courantes :

#### Solution 1 : Redémarrer Logstash

Si Logstash ne détecte pas les nouveaux fichiers :

```bash
docker-compose restart logstash
```

#### Solution 2 : Supprimer le sincedb de Logstash

Le sincedb garde en mémoire les fichiers déjà traités. Pour forcer le retraitement :

```bash
# Arrêter Logstash
docker-compose stop logstash

# Supprimer les fichiers sincedb
docker-compose exec logstash rm -f /usr/share/logstash/data/sincedb_*

# Redémarrer Logstash
docker-compose start logstash
```

#### Solution 3 : Vérifier les permissions des fichiers

```bash
# Vérifier les permissions
docker-compose exec webapp ls -la /app/logstash_watch/

# Si nécessaire, corriger les permissions
docker-compose exec webapp chmod 644 /app/logstash_watch/*
```

#### Solution 4 : Vérifier le format des fichiers

Assurez-vous que vos fichiers CSV ont le bon format :

```csv
timestamp,level,service,message,ip,status_code,response_time
2025-01-23 10:30:00,INFO,web-server,User login successful,192.168.1.10,200,45.2
```

#### Solution 5 : Forcer le rafraîchissement du dashboard

1. Cliquer sur le bouton "Actualiser" dans le dashboard
2. Attendre 10-30 secondes (le dashboard se rafraîchit automatiquement)
3. Vérifier dans Kibana : http://localhost:5601

### Vérification complète du flux :

1. **Upload réussi** : Le fichier apparaît dans `/api/v1/files`
2. **Fichier copié** : Le fichier est dans `backend/logstash_watch/`
3. **Logstash traite** : Voir dans `docker-compose logs logstash`
4. **Elasticsearch indexe** : Vérifier avec `curl http://localhost:9200/logs-*/_count`
5. **Dashboard affiche** : Les stats se mettent à jour automatiquement

### Commandes utiles :

```bash
# Voir tous les logs des services
docker-compose logs -f

# Voir uniquement les erreurs
docker-compose logs | grep -i error

# Vérifier le statut des services
docker-compose ps

# Redémarrer tous les services
docker-compose restart

# Reconstruire et redémarrer
docker-compose up -d --build
```

### Problèmes connus :

#### Logstash ne démarre pas
- Vérifier la mémoire disponible (minimum 2GB)
- Vérifier les logs : `docker-compose logs logstash`

#### Elasticsearch "yellow" status
- Normal pour un seul nœud
- Pour "green", ajouter des replicas dans la config

#### Fichiers traités plusieurs fois
- C'est normal avec le système de timestamp
- Logstash ignore les doublons basés sur le sincedb

### Support supplémentaire :

Si le problème persiste :
1. Vérifier les logs complets : `docker-compose logs > logs.txt`
2. Vérifier la configuration : `docker-compose config`
3. Vérifier l'espace disque : `df -h`
4. Vérifier la mémoire : `free -h`
