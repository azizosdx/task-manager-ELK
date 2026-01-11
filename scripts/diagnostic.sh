#!/bin/bash

# Script de diagnostic pour vérifier l'état de la stack ELK

echo "=========================================="
echo "DIAGNOSTIC STACK ELK"
echo "=========================================="
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Vérifier les services Docker
echo "1. Vérification des services Docker..."
if docker compose ps | grep -q "Up"; then
    echo -e "${GREEN}✓ Services Docker actifs${NC}"
    docker compose ps
else
    echo -e "${RED}✗ Services Docker non démarrés${NC}"
    echo "Lancez: docker compose up -d"
    exit 1
fi
echo ""

# 2. Vérifier Elasticsearch
echo "2. Vérification Elasticsearch..."
ES_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9200/_cluster/health)
if [ "$ES_STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Elasticsearch accessible${NC}"
    echo "Health:"
    curl -s http://localhost:9200/_cluster/health | python3 -m json.tool
else
    echo -e "${RED}✗ Elasticsearch non accessible (code: $ES_STATUS)${NC}"
fi
echo ""

# 3. Vérifier les index Elasticsearch
echo "3. Vérification des index Elasticsearch..."
INDICES=$(curl -s http://localhost:9200/_cat/indices?v)
if echo "$INDICES" | grep -q "logs-"; then
    echo -e "${GREEN}✓ Index logs-* trouvés${NC}"
    echo "$INDICES"
else
    echo -e "${YELLOW}⚠ Aucun index logs-* trouvé${NC}"
fi
echo ""

# 4. Compter les documents
echo "4. Nombre de documents dans Elasticsearch..."
COUNT=$(curl -s http://localhost:9200/logs-*/_count | python3 -c "import sys, json; print(json.load(sys.stdin)['count'])")
if [ "$COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ $COUNT documents trouvés${NC}"
else
    echo -e "${YELLOW}⚠ Aucun document trouvé (0 documents)${NC}"
fi
echo ""

# 5. Vérifier Logstash
echo "5. Vérification Logstash..."
LS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9600/_node/stats)
if [ "$LS_STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Logstash accessible${NC}"
    echo "Pipelines actifs:"
    curl -s http://localhost:9600/_node/pipelines | python3 -c "import sys, json; data=json.load(sys.stdin); [print(f\"  - {p}\") for p in data['pipelines'].keys()]"
else
    echo -e "${RED}✗ Logstash non accessible (code: $LS_STATUS)${NC}"
fi
echo ""

# 6. Vérifier les fichiers dans logstash_watch
echo "6. Fichiers dans logstash_watch..."
if [ -d "backend/logstash_watch" ]; then
    FILES=$(ls -1 backend/logstash_watch/*.{csv,json,txt} 2>/dev/null | wc -l)
    if [ "$FILES" -gt 0 ]; then
        echo -e "${GREEN}✓ $FILES fichier(s) trouvé(s)${NC}"
        ls -lh backend/logstash_watch/*.{csv,json,txt} 2>/dev/null | awk '{print "  - " $9 " (" $5 ")"}'
    else
        echo -e "${YELLOW}⚠ Aucun fichier dans logstash_watch${NC}"
    fi
else
    echo -e "${RED}✗ Dossier logstash_watch non trouvé${NC}"
fi
echo ""

# 7. Vérifier Kibana
echo "7. Vérification Kibana..."
KIBANA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5601/api/status)
if [ "$KIBANA_STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Kibana accessible${NC}"
    echo "URL: http://localhost:5601"
    echo ""
    echo -e "${YELLOW}⚠ IMPORTANT: Dans Kibana, créez un index pattern 'logs-*'${NC}"
    echo "  1. Allez dans Management > Stack Management > Index Patterns"
    echo "  2. Créez un pattern: logs-*"
    echo "  3. Sélectionnez @timestamp comme champ de temps"
else
    echo -e "${RED}✗ Kibana non accessible (code: $KIBANA_STATUS)${NC}"
fi
echo ""

# 8. Vérifier les logs récents de Logstash
echo "8. Derniers logs Logstash (erreurs possibles)..."
docker compose logs --tail=20 logstash | grep -i "error\|exception\|failed" || echo "Aucune erreur récente"
echo ""

# 9. Vérifier le template d'index
echo "9. Vérification du template d'index..."
TEMPLATE=$(curl -s http://localhost:9200/_index_template/logs-template 2>/dev/null)
if echo "$TEMPLATE" | grep -q "logs-template"; then
    echo -e "${GREEN}✓ Template logs-template existe${NC}"
else
    echo -e "${YELLOW}⚠ Template logs-template non trouvé${NC}"
    echo "  Le template sera créé automatiquement par l'application Flask"
fi
echo ""

# Résumé
echo "=========================================="
echo "RÉSUMÉ"
echo "=========================================="
if [ "$COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ Elasticsearch contient $COUNT documents${NC}"
    echo ""
    echo "Pour voir les données dans Kibana:"
    echo "1. Ouvrez http://localhost:5601"
    echo "2. Créez un index pattern 'logs-*'"
    echo "3. Sélectionnez @timestamp comme champ de temps"
    echo "4. Créez des visualisations"
else
    echo -e "${YELLOW}⚠ Aucun document dans Elasticsearch${NC}"
    echo ""
    echo "Actions à effectuer:"
    echo "1. Vérifiez que Logstash traite les fichiers: docker compose logs -f logstash"
    echo "2. Upload un fichier via l'interface web: http://localhost:5000/upload-page"
    echo "3. Attendez 10-30 secondes"
    echo "4. Relancez ce script pour vérifier"
fi
echo ""
