import json
import os
import re
import socket
import threading
from datetime import datetime
from collections import defaultdict

LOG_FILE = "logs/attempts.json"
HOST = "0.0.0.0"
PORT = 2222
CLIENT_TIMEOUT = 10  # secondes : une connexion muette ne bloque pas un thread

attempts = []
stats = defaultdict(int)
lock = threading.Lock()  # plusieurs clients peuvent écrire en même temps


def save_logs():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w") as f:
        json.dump({
            "attempts": attempts,
            "stats": dict(stats)
        }, f, indent=2)


def fake_ssh_banner():
    return b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.5\r\n"


def parse_client_data(data):
    """Extrait la version du client SSH et, si le texte est en clair, les identifiants."""
    version = re.match(r"SSH-\d\.\d+-(\S+)", data)
    username = re.search(r"\buser(?:name)?[ =:]+(\S+)", data, re.IGNORECASE)
    password = re.search(r"\bpass(?:word)?[ =:]+(\S+)", data, re.IGNORECASE)
    return {
        "client": version.group(1) if version else "unknown",
        "username": username.group(1) if username else "unknown",
        "password": password.group(1) if password else "unknown",
    }


def handle_client(conn, addr):
    ip = addr[0]
    print(f"[+] Connexion depuis {ip}")

    try:
        conn.settimeout(CLIENT_TIMEOUT)
        conn.sendall(fake_ssh_banner())
        try:
            data = conn.recv(1024).decode("utf-8", errors="ignore").strip()
        except (socket.timeout, ConnectionResetError):
            data = ""  # scan de port : la connexion compte quand même

        attempt = {
            "ip": ip,
            **parse_client_data(data),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "raw": data[:200]
        }

        with lock:
            attempts.append(attempt)
            stats[ip] += 1
            save_logs()

        # !r : les caractères de contrôle envoyés par le client ne sont pas interprétés
        print(f"  IP: {ip} | client: {attempt['client']!r} | user: {attempt['username']!r} | {attempt['timestamp']}")

    except OSError as e:
        print(f"Erreur avec {ip} : {e}")
    finally:
        conn.close()


def start_honeypot():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(10)
    print(f"[*] Honeypot SSH en écoute sur le port {PORT}...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.daemon = True
        thread.start()


if __name__ == "__main__":
    start_honeypot()
