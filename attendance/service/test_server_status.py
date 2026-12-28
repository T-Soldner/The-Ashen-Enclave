import unittest
from unittest.mock import patch, AsyncMock, MagicMock, call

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


class AnnouncementTests(unittest.IsolatedAsyncioTestCase):
    async def watch(self, error, samples, posted=False):
        client = MagicMock()
        client.wait_until_ready = AsyncMock()
        client.is_closed.side_effect = [False]*len(samples) + [True]
        channel = client.get_channel.return_value
        channel.guild.id = 1
        channel.send = AsyncMock(side_effect=[error,None,None])
        async def history(**kwargs):
            if posted:
                yield MagicMock(author=client.user,content="Arma server is down.")
        channel.history = history
        now = 0
        async def tick(seconds):
            nonlocal now
            now += seconds
        with patch.object(server,"probe",side_effect=samples), patch.object(server.asyncio,"sleep",tick), \
                patch.object(server,"monotonic",lambda: now):
            await server.watch(client,1,2)
        return channel.send.await_args_list

    async def test_retries_failed_change_not_initial_status(self):
        down = call("Arma server is down.")
        self.assertEqual(await self.watch(PermissionError(),[True]*2+[False]*7),[down,down])
        self.assertEqual(await self.watch(PermissionError(),[True]*2+[False]*3+[True]*4),[down])

    async def test_timeout_checks_history_before_retry(self):
        down = call("Arma server is down.")
        samples = [True]*2+[False]*5+[True]*2
        self.assertEqual(await self.watch(TimeoutError(),samples,True),[down,call("Arma server is up.")])
        self.assertEqual(await self.watch(TimeoutError(),samples),[down,down,call("Arma server is up.")])
