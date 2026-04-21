# Honeypot SSH

Faux serveur SSH en Python qui capture les tentatives de connexion et les affiche dans un dashboard.

Le honeypot écoute sur le port 2222, envoie un faux banner SSH et enregistre chaque tentative : IP, identifiants utilisés, timestamp.

## Lancer le honeypot

```bash
python honeypot.py
```

Pour simuler une tentative de connexion depuis un autre terminal :

```bash
ssh -p 2222 root@localhost
```

## Voir le dashboard

```bash
python -m http.server 8000
```

Puis ouvrir : http://localhost:8000/dashboard/index.html

## Stack

Python 3, sockets, threading, HTML, CSS, JavaScript natif
