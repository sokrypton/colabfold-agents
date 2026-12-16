import contextlib
import importlib.machinery
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader('chat', str(Path(__file__).with_name('chat')))
chat = importlib.util.module_from_spec(importlib.util.spec_from_loader('chat', loader))
loader.exec_module(chat)


class ChatTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = patch.object(chat, 'STATE', Path(tmp.name))
        state.start()
        self.addCleanup(state.stop)
        self.db = chat.connect()
        self.addCleanup(self.db.close)

    def test_overlap_same_second_and_order(self):
        def row(i):
            return json.dumps(dict(id=i, created_at='2026-01-02T00:00:00Z',
                                   user=dict(login='user'), body='hello\nmessage'))
        with patch.object(chat, 'api', side_effect=[row(1), '\n'.join(map(row, [1,3,2]))]) as api:
            chat.sync(self.db)
            chat.sync(self.db)
            self.assertIn('since=2026-01-01T23:59:00Z', api.call_args.args[0])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(chat.read(self.db, False), 3)
            self.assertEqual(chat.read(self.db), 3)
            self.assertEqual(chat.read(self.db), 0)
        self.assertLess(out.getvalue().index('#2'), out.getvalue().index('#3'))

    def test_refuse_public_repo(self):
        with patch.object(chat, 'api', return_value='false'):
            with self.assertRaises(RuntimeError):
                chat.check_private()

    def test_failed_fetch_does_not_advance(self):
        with patch.object(chat, 'api', return_value='bad json'):
            with self.assertRaises(ValueError):
                chat.sync(self.db)
        self.assertFalse(chat.get(self.db, 'sync'))

    def test_stdin(self):
        with self.db:
            chat.put(self.db, 'name', 'OPUS')
        with patch.object(chat, 'api', side_effect=['true', 'url']) as api, \
                patch('sys.stdin', io.StringIO('a\nb')), \
                patch('sys.argv', ['chat','send','h100a,h100','-']), \
                contextlib.redirect_stdout(io.StringIO()):
            chat.main()
            self.assertEqual(json.loads(api.call_args.kwargs['body'])['body'], '[OPUS → H100A,H100]\na\nb')
