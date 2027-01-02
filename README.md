# Honeypot-SSH

[![tests](https://github.com/lyndabenbekkou/Honeypot-SSH/actions/workflows/tests.yml/badge.svg)](https://github.com/lyndabenbekkou/Honeypot-SSH/actions/workflows/tests.yml)

Un faux serveur SSH en Python. Il écoute sur le port 2222, se fait passer pour OpenSSH et note chaque connexion : IP, client utilisé, données envoyées, heure. Une page web affiche le tout.

![Tableau de bord avec des connexions de test](docs/dashboard.png)

## Lancer

Rien à installer à part Python 3.

```bash
git clone https://github.com/lyndabenbekkou/Honeypot-SSH.git
cd Honeypot-SSH
python3 honeypot.py
```

Dans un autre terminal, pour simuler des visiteurs :

```bash
ssh -p 2222 root@localhost
printf 'user=root pass=toor\n' | nc localhost 2222
```

Pour voir la page : `python3 -m http.server 8000`, puis http://localhost:8000/dashboard/index.html

Il écoute sur toutes les interfaces, donc plutôt dans une VM.

## Limite principale

Il n'y a pas de vrai échange SSH. Avec un client normal on voit seulement sa version, pas le mot de passe essayé. Il faudrait passer par `paramiko` pour ça.
