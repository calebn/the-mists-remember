import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'rules' / 'tablelight.py'


class EvidenceTests(unittest.TestCase):
    def test_capture_and_safe_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp) / 'Tablelight-test'
            session.mkdir()
            (session / 'frames').mkdir()
            (session / 'frames/1000.webp').write_bytes(b'frame')
            (session / 'session.json').write_text(json.dumps({'started': '2026-01-01T00:00:00Z'}))
            (session / 'chat.jsonl').write_text(json.dumps({'ms': 2000, 'at': '2026-01-01T00:00:02Z', 'speaker': 'A', 'text': 'Hello'}) + '\n')
            (session / 'timeline.jsonl').write_text(json.dumps({'ms': 1000, 'frame': 'frames/1000.webp'}) + '\n' + json.dumps({'ms': 2000, 'frame': '../secret'}) + '\n')
            animation = 'a' * 64 + '.webm'
            (session / animation).write_bytes(b'clip')
            (session / 'assets.json').write_text(json.dumps({'assets': [{'id': 'bad', 'filename': '../secret'}, {'id': 'images-1', 'filename': animation, 'animated': True}]}))
            (session / 'effects.jsonl').write_text(json.dumps({'ms': 1000, 'filename': animation, 'frame': 'frames/1000.webp', 'boxXYWH': [41, 22, 60, 60]}))
            result = subprocess.run([sys.executable, str(SCRIPT), tmp, '--audio-start', '2026-01-01T00:00:00Z'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = (session / 'evidence.md').read_text()
            self.assertIn('audio 00:00:02', text)
            self.assertIn('at x=41, y=22, 60 × 60', text)
            self.assertIn('(frames/1000.webp)', text)
            self.assertNotIn('../secret', text)
            self.assertIn('unsafe', text)

    def test_ambiguous_and_missing_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'Tablelight-a').mkdir()
            (root / 'Tablelight-b').mkdir()
            result = subprocess.run([sys.executable, str(SCRIPT), tmp], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            result = subprocess.run([sys.executable, str(SCRIPT), str(root / 'Tablelight-a')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('chat.jsonl: unavailable', (root / 'Tablelight-a/evidence.md').read_text())


if __name__ == '__main__':
    unittest.main()
