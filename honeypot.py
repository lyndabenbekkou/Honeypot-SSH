import socket
import threading
import json
import os
from datetime import datetime
from collections import defaultdict

LOG_FILE = "logs/attempts.json"
HOST = "0.0.0.0"
PORT = 2222

os.makedirs("logs", exist_ok=True)

attempts = []
stats = defaultdict(int)


def save_logs():
    with open(LOG_FILE, "w") as f:
        json.dump({
            "attempts": attempts,
            "stats": dict(stats)
        }, f, indent=2)


def fake_ssh_banner():
    return b"SSH-2.0-OpenSSH_8.2p1 Ubuntu-4ubuntu0.5\r\n"


def handle_client(conn, addr):
    ip = addr[0]
    print(f"[+] Connexion depuis {ip}")

    try:
        conn.send(fake_ssh_banner())
        data = conn.recv(1024).decode("utf-8", errors="ignore").strip()

        # On essaye d'extraire un identifiant ou mot de passe de la requête
        username = "unknown"
        password = "unknown"

        if "user" in data.lower():
            username = data.split("user")[-1].strip()
        if "pass" in data.lower():
            password = data.split("pass")[-1].strip()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        attempt = {
            "ip": ip,
            "username": username,
            "password": password,
            "timestamp": timestamp,
            "raw": data[:200]
        }

        attempts.append(attempt)
        stats[ip] += 1

        print(f"  IP: {ip} | user: {username} | pass: {password} | {timestamp}")

        save_logs()

    except Exception as e:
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
    