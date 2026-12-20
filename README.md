# Honeypot SSH

Faux serveur SSH écrit en Python. Il expose une bannière OpenSSH sur le port 2222, enregistre chaque connexion (IP source, données reçues, horodatage) et affiche les résultats dans un tableau de bord web.

## Objectif

Comprendre comment un honeypot à faible interaction attire et journalise les connexions, et produire des données exploitables (IP les plus actives, identifiants tentés).

## Technologies

- Python 3 : `socket`, `threading`, `json`
- Tableau de bord : HTML, CSS, JavaScript sans framework

## Installation et utilisation

Aucune dépendance externe.

```bash
git clone https://github.com/lyndabenbekkou/Honeypot-SSH.git
cd Honeypot-SSH
python3 honeypot.py
```

Dans un autre terminal, simuler une connexion :

```bash
ssh -p 2222 root@localhost
```

Les connexions sont écrites dans `logs/attempts.json`. Pour afficher le tableau de bord :

```bash
python3 -m http.server 8000
```

puis ouvrir http://localhost:8000/dashboard/index.html

Le serveur écoute sur `0.0.0.0`. A lancer sur une machine de test ou une VM, pas sur un poste exposé.

## Structure

```
honeypot.py          serveur TCP, bannière SSH, journalisation JSON
dashboard/           page HTML qui lit logs/attempts.json
logs/                créé au lancement (ignoré par git)
```

## Limites et suites possibles

- Pas de vrai échange SSH : un client OpenSSH envoie sa version puis l'échange de clés chiffré, donc les identifiants ne sont pas lisibles dans ce cas. Ils le sont seulement si le client envoie du texte brut (netcat, scripts).
- Suite prévue : utiliser `paramiko` pour gérer l'authentification et capturer le couple utilisateur / mot de passe.
- Ajouter une géolocalisation des IP et une rotation des logs.
