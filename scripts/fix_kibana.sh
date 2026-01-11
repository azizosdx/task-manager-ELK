#!/bin/bash

# Script pour créer automatiquement l'index pattern dans Kibana

echo "=========================================="
echo "CONFIGURATION KIBANA - Index Pattern"
echo "=========================================="
echo ""

KIBANA_URL="http://localhost:5601"
ES_URL="http://localhost:9200"

# Vérifier que Kibana est accessible
echo "1. Vérification de Kibana..."
if ! curl -s -f "$KIBANA_URL/api/status" > /dev/null; then
    echo "❌ Kibana n'est pas accessible sur $KIBANA_URL"
    echo "   Assurez-vous que Kibana est démarré: docker-compose up -d kibana"
    exit 1
fi
echo "✓ Kibana accessible"
echo ""

# Vérifier qu'il y a des index
echo "2. Vérification des index Elasticsearch..."
INDICES=$(curl -s "$ES_URL/_cat/indices/logs-*?v" 2>/dev/null)
if [ -z "$INDICES" ] || echo "$INDICES" | grep -q "index"; then
    echo "⚠ Aucun index logs-* trouvé"
    echo ""
    echo "Les index seront créés automatiquement quand Logstash traitera des fichiers."
    echo "Pour créer des données de test:"
    echo "  cd scripts && python3 generate_fake_logs.py"
    echo ""
else
    echo "✓ Index trouvés:"
    echo "$INDICES"
    echo ""
fi

# Instructions manuelles
echo "=========================================="
echo "INSTRUCTIONS POUR CRÉER L'INDEX PATTERN"
echo "=========================================="
echo ""
echo "Kibana nécessite une configuration manuelle via l'interface web:"
echo ""
echo "1. Ouvrez Kibana dans votre navigateur:"
echo "   $KIBANA_URL"
echo ""
echo "2. Allez dans:"
echo "   Management > Stack Management > Index Patterns"
echo ""
echo "3. Cliquez sur 'Create index pattern'"
echo ""
echo "4. Entrez le pattern:"
echo "   logs-*"
echo ""
echo "5. Cliquez sur 'Next step'"
echo ""
echo "6. Sélectionnez le champ de temps:"
echo "   @timestamp"
echo ""
echo "7. Cliquez sur 'Create index pattern'"
echo ""
echo "8. Vous pouvez maintenant créer des visualisations dans:"
echo "   Analytics > Discover"
echo "   Analytics > Dashboard"
echo ""
echo "=========================================="
echo "VÉRIFICATION RAPIDE"
echo "=========================================="
echo ""
echo "Pour vérifier que tout fonctionne:"
echo ""
echo "1. Vérifiez les index:"
echo "   curl $ES_URL/_cat/indices/logs-*?v"
echo ""
echo "2. Comptez les documents:"
echo "   curl -s $ES_URL/logs-*/_count | python3 -m json.tool"
echo ""
echo "3. Voir un exemple de document:"
echo "   curl -s $ES_URL/logs-*/_search?size=1 | python3 -m json.tool"
echo ""
