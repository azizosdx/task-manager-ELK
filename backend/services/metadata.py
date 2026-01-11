"""
Service de gestion des métadonnées de fichiers dans MongoDB
"""
from pymongo import MongoClient
from config import MONGO_URI, MONGO_DATABASE
from datetime import datetime
import os
import logging
from bson import ObjectId

logger = logging.getLogger(__name__)

# Client MongoDB
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[MONGO_DATABASE].files
    # Test de connexion
    client.admin.command('ping')
    logger.info("Connexion MongoDB établie")
except Exception as e:
    logger.error(f"Erreur de connexion MongoDB: {str(e)}")
    db = None


def fix_preview_structure(preview):
    """
    Convertit le preview en structure compatible MongoDB.
    - Si DataFrame → list of records
    - Si dict avec clés numériques → conversion
    """
    # Si c'est un DataFrame (Pandas)
    if hasattr(preview, "to_dict"):
        return preview.to_dict(orient="records")

    # Si c'est un dict contenant des clés numériques
    if isinstance(preview, dict):
        try:
            # Vérifie si les clés sont numériques
            numeric_keys = all(isinstance(k, int) for k in list(preview.keys()))
            if numeric_keys:
                # Convertit en liste
                return [preview[k] for k in sorted(preview.keys())]
        except:
            pass

    # Sinon, on retourne tel quel (déjà JSON-safe)
    return preview


def save_metadata(filename, extension, preview, path, log_count=0):
    """
    Sauvegarde les métadonnées d'un fichier uploadé
    
    Args:
        filename: Nom du fichier
        extension: Extension du fichier
        preview: Aperçu des données
        path: Chemin du fichier
        log_count: Nombre de logs dans le fichier (optionnel)
    """
    if db is None:
        logger.warning("MongoDB non disponible, métadonnées non sauvegardées")
        return None
    
    try:
        size = os.path.getsize(path)
        preview = fix_preview_structure(preview)

        metadata = {
            "filename": filename,
            "extension": extension,
            "size": size,
            "status": "uploaded",
            "preview": preview,
            "date": datetime.utcnow(),
            "log_count": log_count
        }

        result = db.insert_one(metadata)
        logger.info(f"Métadonnées sauvegardées pour {filename}")
        return str(result.inserted_id)
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde des métadonnées: {str(e)}")
        return None


def update_metadata_status(filename, status, log_count=None):
    """Met à jour le statut d'un fichier"""
    if db is None:
        return False
    
    try:
        update_data = {"status": status}
        if log_count is not None:
            update_data["log_count"] = log_count
        
        db.update_one(
            {"filename": filename},
            {"$set": update_data}
        )
        return True
    except Exception as e:
        logger.error(f"Erreur lors de la mise à jour: {str(e)}")
        return False


def list_metadata():
    """Liste tous les fichiers avec leurs métadonnées"""
    if db is None:
        return []
    
    try:
        docs = list(db.find({}, {"_id": 0}).sort("date", -1))
        # Convertir les dates en string pour JSON
        for doc in docs:
            if "date" in doc and isinstance(doc["date"], datetime):
                doc["date"] = doc["date"].isoformat()
        return docs
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des métadonnées: {str(e)}")
        return []


def get_file_count():
    """Retourne le nombre total de fichiers uploadés"""
    if db is None:
        return 0
    try:
        return db.count_documents({})
    except:
        return 0
