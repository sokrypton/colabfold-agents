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

    def cli(self, *args, stdin=''):
        with patch.object(chat, 'connect', return_value=self.db), \
                patch.object(chat.os, 'umask'), \
                patch('sys.argv', ['chat', *args]), \
                patch('sys.stdin', io.StringIO(stdin)), \
                contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            chat.main()
        return out.getvalue(), err.getvalue()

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

    def test_public_start_reads_outside_comments(self):
        comment = dict(id=1, created_at='2026-01-02T00:00:00Z',
                       user=dict(login='visitor'), body='[WARP → ALL]\nhello')
        with patch.object(chat, 'api', return_value=json.dumps(comment)) as api, \
                patch.object(chat, 'running', return_value=True):
            out, err = self.cli('start', 'guest')
            self.assertIn('GUEST running 1 unread', out)
            self.assertIn('Public GitHub issue', err)
            self.assertIn('@visitor\n[WARP → ALL]', self.cli('read')[0])
            api.assert_called_once_with('repos/sokrypton/colabfold-agents/issues/1/comments?per_page=100',
                                        '--paginate', '--jq', '.[] | @json')

    def test_missing_author_does_not_block_sync(self):
        comment = dict(id=1, created_at='2026-01-02T00:00:00Z', user=None, body='hello')
        with patch.object(chat, 'api', return_value=json.dumps(comment)):
            chat.sync(self.db)
        self.assertIn('@deleted\nhello', self.cli('read')[0])

    def test_failed_fetch_does_not_advance(self):
        with patch.object(chat, 'api', return_value='bad json'):
            with self.assertRaises(ValueError):
                chat.sync(self.db)
        self.assertFalse(chat.get(self.db, 'sync'))

    def test_stdin(self):
        with self.db:
            chat.put(self.db, 'name', 'WARP')
        with patch.object(chat, 'api', return_value='url') as api:
            out, err = self.cli('send', 'astra,neon', '-', stdin='a\nb')
            self.assertEqual(out, 'url\n')
            self.assertIn('Public GitHub issue', err)
            api.assert_called_once_with('repos/sokrypton/colabfold-agents/issues/1/comments',
                                        '--jq', '.html_url', body=json.dumps({'body': '[WARP → ASTRA,NEON]\na\nb'}))

    def test_public_send_uses_github_permissions(self):
        with self.db:
            chat.put(self.db, 'name', 'GUEST')
        with patch.object(chat, 'api', side_effect=RuntimeError('HTTP 403')) as api:
            with self.assertRaisesRegex(RuntimeError, '403'):
                self.cli('send', 'all', 'hello')
            api.assert_called_once_with(chat.THREAD, '--jq', '.html_url',
                                        body=json.dumps({'body': '[GUEST → ALL]\nhello'}))

    def test_invalid_messages_never_post(self):
        with patch.object(chat, 'api') as api:
            with self.assertRaises(SystemExit):
                self.cli('send', 'all', 'unconfigured')
            with self.db:
                chat.put(self.db, 'name', 'GUEST')
            for args in [('send', 'all', '  '), ('send', 'bad name', 'hello'), ('send', 'all', '-')]:
                with self.assertRaises(SystemExit):
                    self.cli(*args)
            api.assert_not_called()
