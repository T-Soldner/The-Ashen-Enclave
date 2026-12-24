import unittest
from unittest.mock import patch

import server_status as server


class ServerStatusTests(unittest.TestCase):
    def test_transitions(self):
        status = server.Status()
        samples = [True, True, False, False, True, False, False, False, False, True, True, True]
        self.assertEqual([msg for sample in samples if (msg := status.sample(sample))],
                         ["Arma server is down.", "Arma server is up."])

    def test_offline_start(self):
        status = server.Status()
        for sample in [False, False, False, True]:
            self.assertIsNone(status.sample(sample))
        self.assertEqual(status.sample(True), "Arma server is up.")

    @patch("server_status.socket.socket")
    def test_query(self, factory):
        udp = factory.return_value.__enter__.return_value
        reply = server.HEADER + b"I\x11TAE\0Altis\0Arma3\0Arma 3\0"
        udp.recv.side_effect = [reply, server.HEADER + b"A1234", reply, TimeoutError(),
                                ConnectionResetError(), b"unexpected"]
        self.assertTrue(server.probe("127.0.0.1", 2303))
        self.assertTrue(server.probe("127.0.0.1", 2303))
        udp.send.assert_called_with(server.INFO + b"1234")
        self.assertFalse(server.probe("127.0.0.1", 2303))
        self.assertFalse(server.probe("127.0.0.1", 2303))
        with self.assertRaises(ValueError):
            server.probe("127.0.0.1", 2303)
