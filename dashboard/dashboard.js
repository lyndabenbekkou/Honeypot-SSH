fetch('../logs/attempts.json')
    .then(response => response.json())
    .then(data => {
        const attempts = data.attempts;
        const stats = data.stats;

        document.getElementById('total').textContent = attempts.length;
        document.getElementById('unique-ips').textContent = Object.keys(stats).length;

        const maxAttempts = Math.max(...Object.values(stats));
        document.getElementById('top-count').textContent = maxAttempts;

        // Top IPs
        const ipsTable = document.getElementById('ips-table');
        Object.entries(stats)
            .sort((a, b) => b[1] - a[1])
            .forEach(([ip, count]) => {
                const barWidth = Math.round((count / maxAttempts) * 100);
                ipsTable.innerHTML += `
                    <tr>
                        <td>${ip}</td>
                        <td>
                            ${count}
                            <div class="bar-container">
                                <div class="bar" style="width: ${barWidth}%"></div>
                            </div>
                        </td>
                        <td><span class="badge">SUSPICIOUS</span></td>
                    </tr>
                `;
            });

        // Credentials
        const credTable = document.getElementById('credentials-table');
        attempts.forEach(a => {
            credTable.innerHTML += `
                <tr>
                    <td>${a.timestamp}</td>
                    <td>${a.ip}</td>
                    <td>${a.username}</td>
                    <td>${a.password}</td>
                </tr>
            `;
        });
    })
    .catch(err => {
        document.body.innerHTML += '<p style="color:red;text-align:center">Lance honeypot.py dabord pour générer les logs</p>';
    });
    