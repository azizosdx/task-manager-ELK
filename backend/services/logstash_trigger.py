import shutil
import os
from datetime import datetime
from config import LOGSTASH_FOLDER, UPLOAD_FOLDER

def move_to_logstash(filename):
    """
    Copie un fichier du dossier uploads vers le dossier surveillé par Logstash
    Pour forcer Logstash à traiter le fichier, on ajoute un timestamp au nom
    
    Args:
        filename: Nom du fichier à copier
    
    Returns:
        str: Chemin de destination du fichier
    """
    # Utiliser os.path.join pour construire correctement les chemins
    src = os.path.join(UPLOAD_FOLDER, filename)
    
    # Vérifier que le fichier source existe
    if not os.path.exists(src):
        raise FileNotFoundError(f"Fichier source non trouvé: {src}")
    
    # Créer le dossier de destination s'il n'existe pas
    os.makedirs(LOGSTASH_FOLDER, exist_ok=True)
    
    # Ajouter un timestamp au nom du fichier pour forcer Logstash à le traiter
    # Cela évite que Logstash ignore le fichier s'il a déjà été traité
    name, ext = os.path.splitext(filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    new_filename = f"{name}_{timestamp}{ext}"
    dest = os.path.join(LOGSTASH_FOLDER, new_filename)
    
    # Copier le fichier avec le nouveau nom
    shutil.copy(src, dest)
    
    # Aussi copier avec le nom original pour compatibilité
    dest_original = os.path.join(LOGSTASH_FOLDER, filename)
    shutil.copy(src, dest_original)
    
    return dest
