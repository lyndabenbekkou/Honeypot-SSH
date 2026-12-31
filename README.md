# Honeypot SSH

[![tests](https://github.com/lyndabenbekkou/Honeypot-SSH/actions/workflows/tests.yml/badge.svg)](https://github.com/lyndabenbekkou/Honeypot-SSH/actions/workflows/tests.yml)

Faux serveur SSH écrit en Python. Il expose une bannière OpenSSH sur le port 2222, enregistre chaque connexion (IP source, version du client SSH, données reçues, horodatage) et affiche les résultats dans un tableau de bord web.

![Tableau de bord avec des connexions de test](docs/dashboard.png)

## Objectif

Comprendre comment un honeypot à faible interaction attire et journalise les connexions, et produire des données exploitables (IP les plus actives, clients SSH utilisés, identifiants envoyés en clair).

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

Puis simuler un client qui envoie des identifiants en clair :

```bash
printf 'user=root pass=toor\n' | nc localhost 2222
```

Les connexions sont écrites dans `logs/attempts.json`. Pour afficher le tableau de bord :

```bash
python3 -m http.server 8000
```

puis ouvrir http://localhost:8000/dashboard/index.html

## Sécurité

- Le contenu envoyé par un attaquant est affiché avec `textContent` : un nom d'utilisateur comme `<img src=x onerror=...>` reste du texte dans le tableau de bord.
- Une connexion muette est fermée au bout de 10 secondes, et un verrou protège l'écriture des logs quand plusieurs clients arrivent en même temps.
- Le serveur écoute sur `0.0.0.0`. À lancer sur une machine de test ou une VM, pas sur un poste exposé.

## Structure

```
honeypot.py          serveur TCP, bannière SSH, journalisation JSON
dashboard/           page HTML qui lit logs/attempts.json
tests/               tests unitaires
logs/                créé au lancement (ignoré par git)
```

## Limites et suites possibles

- Pas de vrai échange SSH : un client OpenSSH envoie sa version puis l'échange de clés chiffré, donc seule la version du client est lisible dans ce cas. Les identifiants le sont seulement si le client envoie du texte brut (netcat, scripts).
- Suite prévue : utiliser `paramiko` pour gérer l'authentification et capturer le couple utilisateur / mot de passe.
- Ajouter une géolocalisation des IP et une rotation des logs.
