// Charge logs/attempts.json écrit par honeypot.py
// Tout ce que l'attaquant envoie passe par textContent, jamais par innerHTML,
// pour éviter une XSS dans le tableau de bord.

function cell(content) {
    const td = document.createElement('td');
    if (content instanceof Node) {
        td.appendChild(content);
    } else {
        td.textContent = content;
    }
    return td;
}

function addRow(tableId, values) {
    const row = document.createElement('tr');
    values.forEach(value => row.appendChild(cell(value)));
    document.getElementById(tableId).appendChild(row);
}

function badge(text) {
    const span = document.createElement('span');
    span.className = 'badge';
    span.textContent = text;
    return span;
}

function countWithBar(count, max) {
    const fragment = document.createDocumentFragment();
    const container = document.createElement('div');
    const bar = document.createElement('div');
    container.className = 'bar-container';
    bar.className = 'bar';
    bar.style.width = `${Math.round((count / max) * 100)}%`;
    container.appendChild(bar);
    fragment.append(String(count), container);
    return fragment;
}

fetch('../logs/attempts.json')
    .then(response => response.json())
    .then(data => {
        const ips = Object.entries(data.stats).sort((a, b) => b[1] - a[1]);
        const maxAttempts = ips.length ? ips[0][1] : 0;

        document.getElementById('total').textContent = data.attempts.length;
        document.getElementById('unique-ips').textContent = ips.length;
        document.getElementById('top-count').textContent = maxAttempts;

        ips.forEach(([ip, count]) => addRow('ips-table', [
            ip, countWithBar(count, maxAttempts), badge('SUSPICIOUS')
        ]));

        data.attempts.forEach(a => addRow('credentials-table', [
            a.timestamp, a.ip, a.client, a.username, a.password
        ]));
    })
    .catch(err => {
        console.error('Erreur lors du chargement des logs :', err);
        const message = document.createElement('p');
        message.className = 'error';
        message.textContent = "Aucun log : lancer d'abord honeypot.py et simuler une connexion.";
        document.body.appendChild(message);
    });
