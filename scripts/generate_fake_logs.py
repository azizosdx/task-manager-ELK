#!/usr/bin/env python3
"""
Script de génération de logs de test pour le projet ELK
Génère des fichiers CSV, JSON et TXT avec des logs réalistes
"""
import csv
import json
import random
from datetime import datetime, timedelta
import os

# Services et niveaux de log
SERVICES = ['web-server', 'api-gateway', 'database', 'auth-service', 'payment-service', 
            'notification-service', 'analytics', 'cache-service']
LEVELS = ['INFO', 'WARN', 'ERROR', 'DEBUG']
IP_ADDRESSES = ['192.168.1.10', '192.168.1.11', '10.0.0.5', '172.16.0.20', '192.168.1.100']
STATUS_CODES = [200, 201, 400, 401, 403, 404, 500, 502, 503]

# Messages de log
MESSAGES = {
    'INFO': [
        'User login successful',
        'Request processed successfully',
        'Cache hit for key: {key}',
        'Database query executed in {time}ms',
        'File uploaded: {filename}',
        'Session created for user: {user}',
        'API endpoint called: {endpoint}',
    ],
    'WARN': [
        'Slow query detected: {query} took {time}ms',
        'High memory usage: {percent}%',
        'Rate limit approaching: {count} requests/min',
        'Deprecated API endpoint used: {endpoint}',
        'Connection pool nearly exhausted',
    ],
    'ERROR': [
        'Database connection failed: {error}',
        'Authentication failed for user: {user}',
        'File not found: {filename}',
        'Internal server error: {error}',
        'Timeout waiting for response from {service}',
        'Payment processing failed: {reason}',
    ],
    'DEBUG': [
        'Processing request ID: {id}',
        'Cache miss for key: {key}',
        'Validating input parameters',
        'Executing database transaction',
    ]
}


def generate_timestamp(start_date=None, days_back=7):
    """Génère un timestamp aléatoire"""
    if start_date is None:
        start_date = datetime.now()
    random_days = random.randint(0, days_back)
    random_hours = random.randint(0, 23)
    random_minutes = random.randint(0, 59)
    random_seconds = random.randint(0, 59)
    
    timestamp = start_date - timedelta(days=random_days, hours=random_hours, 
                                       minutes=random_minutes, seconds=random_seconds)
    return timestamp


def generate_log_message(level):
    """Génère un message de log réaliste"""
    template = random.choice(MESSAGES[level])
    
    # Remplacer les placeholders
    replacements = {
        'key': f'cache_key_{random.randint(1, 1000)}',
        'time': random.randint(10, 5000),
        'filename': f'file_{random.randint(1, 100)}.txt',
        'user': f'user_{random.randint(1, 1000)}',
        'endpoint': f'/api/v{random.randint(1, 3)}/endpoint',
        'query': 'SELECT * FROM users',
        'percent': random.randint(70, 95),
        'count': random.randint(80, 120),
        'error': 'Connection timeout',
        'id': random.randint(1000, 9999),
        'service': random.choice(SERVICES),
        'reason': 'Insufficient funds'
    }
    
    message = template
    for key, value in replacements.items():
        message = message.replace(f'{{{key}}}', str(value))
    
    return message


def generate_csv_logs(filename, num_logs=1000):
    """Génère un fichier CSV de logs"""
    print(f"Génération de {num_logs} logs CSV dans {filename}...")
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        # En-têtes
        writer.writerow(['timestamp', 'level', 'service', 'message', 'ip', 'status_code', 'response_time'])
        
        for _ in range(num_logs):
            timestamp = generate_timestamp()
            level = random.choice(LEVELS)
            service = random.choice(SERVICES)
            message = generate_log_message(level)
            ip = random.choice(IP_ADDRESSES)
            status_code = random.choice(STATUS_CODES) if level != 'DEBUG' else None
            response_time = round(random.uniform(10, 500), 2) if status_code else None
            
            writer.writerow([
                timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                level,
                service,
                message,
                ip,
                status_code or '',
                response_time or ''
            ])
    
    print(f"✓ Fichier CSV créé: {filename} ({os.path.getsize(filename)} bytes)")


def generate_json_logs(filename, num_logs=1000):
    """Génère un fichier JSON de logs"""
    print(f"Génération de {num_logs} logs JSON dans {filename}...")
    
    logs = []
    for _ in range(num_logs):
        timestamp = generate_timestamp()
        level = random.choice(LEVELS)
        service = random.choice(SERVICES)
        message = generate_log_message(level)
        ip = random.choice(IP_ADDRESSES)
        status_code = random.choice(STATUS_CODES) if level != 'DEBUG' else None
        response_time = round(random.uniform(10, 500), 2) if status_code else None
        
        log = {
            'timestamp': timestamp.isoformat(),
            'level': level,
            'service': service,
            'message': message,
            'ip': ip
        }
        
        if status_code:
            log['status_code'] = status_code
        if response_time:
            log['response_time'] = response_time
        
        logs.append(log)
    
    with open(filename, 'w') as f:
        json.dump(logs, f, indent=2)
    
    print(f"✓ Fichier JSON créé: {filename} ({os.path.getsize(filename)} bytes)")


def generate_txt_logs(filename, num_logs=1000):
    """Génère un fichier TXT de logs"""
    print(f"Génération de {num_logs} logs TXT dans {filename}...")
    
    with open(filename, 'w') as f:
        for _ in range(num_logs):
            timestamp = generate_timestamp()
            level = random.choice(LEVELS)
            service = random.choice(SERVICES)
            message = generate_log_message(level)
            ip = random.choice(IP_ADDRESSES)
            
            # Format de log standard
            log_line = f"{timestamp.isoformat()} [{level}] {service}: {message} (IP: {ip})\n"
            f.write(log_line)
    
    print(f"✓ Fichier TXT créé: {filename} ({os.path.getsize(filename)} bytes)")


def main():
    """Fonction principale"""
    # Créer le dossier de sortie (relatif au script)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    output_dir = os.path.join(project_dir, 'backend', 'logstash_watch')
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 60)
    print("Générateur de Logs de Test pour ELK Stack")
    print("=" * 60)
    print()
    
    # Générer les fichiers
    generate_csv_logs(os.path.join(output_dir, 'test_logs.csv'), num_logs=2000)
    generate_json_logs(os.path.join(output_dir, 'test_logs.json'), num_logs=1500)
    generate_txt_logs(os.path.join(output_dir, 'test_logs.txt'), num_logs=1000)
    
    # Générer des fichiers supplémentaires avec des dates récentes
    today = datetime.now()
    generate_csv_logs(os.path.join(output_dir, 'recent_logs.csv'), num_logs=500)
    generate_json_logs(os.path.join(output_dir, 'recent_logs.json'), num_logs=300)
    
    print()
    print("=" * 60)
    print("✓ Génération terminée!")
    print("=" * 60)
    print(f"Les fichiers ont été créés dans: {os.path.abspath(output_dir)}")
    print()
    print("Vous pouvez maintenant:")
    print("1. Copier ces fichiers dans backend/uploads/ pour les uploader via l'interface web")
    print("2. Ou les laisser dans logstash_watch/ pour qu'ils soient traités automatiquement")


if __name__ == '__main__':
    main()
