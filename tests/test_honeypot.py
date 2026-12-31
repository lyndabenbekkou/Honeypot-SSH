import json
import os
import socket
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import honeypot


class ParseTest(unittest.TestCase):
    def test_version_du_client(self):
        result = honeypot.parse_client_data("SSH-2.0-OpenSSH_9.6")
        self.assertEqual(result["client"], "OpenSSH_9.6")
        self.assertEqual(result["username"], "unknown")

    def test_identifiants_en_clair(self):
        result = honeypot.parse_client_data("USER=root PASS=toor")
        self.assertEqual((result["username"], result["password"]), ("root", "toor"))


class ConnectionTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        honeypot.LOG_FILE = os.path.join(self.folder.name, "logs", "attempts.json")
        honeypot.attempts.clear()
        honeypot.stats.clear()

    def tearDown(self):
        self.folder.cleanup()

    def connect(self, payload, ip="192.0.2.1"):
        server, client = socket.socketpair()
        client.sendall(payload)
        honeypot.handle_client(server, (ip, 40000))
        banner = client.recv(100)
        client.close()
        return banner

    def read_logs(self):
        with open(honeypot.LOG_FILE) as f:
            return json.load(f)

    def test_banniere_et_journal(self):
        self.assertTrue(self.connect(b"SSH-2.0-PuTTY_Release_0.80\r\n").startswith(b"SSH-2.0-OpenSSH"))
        logs = self.read_logs()
        self.assertEqual(logs["stats"], {"192.0.2.1": 1})
        self.assertEqual(logs["attempts"][0]["client"], "PuTTY_Release_0.80")

    def test_connexions_simultanees(self):
        threads = [threading.Thread(target=self.connect, args=(b"SSH-2.0-test\r\n",)) for _ in range(20)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(len(self.read_logs()["attempts"]), 20)


if __name__ == "__main__":
    unittest.main()
