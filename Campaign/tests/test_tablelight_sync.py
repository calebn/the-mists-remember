import gzip
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
import wave

RULES = Path(__file__).resolve().parents[1] / 'rules'
sys.path.insert(0, str(RULES))
from tablelight_sync import align, transcript, recording


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.takes = [
            dict(start=self.start.timestamp()+10, duration=300, audio=0),
            dict(start=self.start.timestamp()+340, duration=90, audio=300),
        ]

    def test_restart_boundaries_and_silence(self):
        locate = align(self.takes, self.start, [], [])
        self.assertIsNone(locate(9999))
        self.assertEqual(locate(10000)['audioMs'], 0)
        self.assertIsNone(locate(310000))
        self.assertIsNone(locate(325000))
        self.assertEqual(locate(344500), dict(take=2, takeMs=4500, audioMs=304500))
        self.assertIsNone(locate(430000))
        self.assertTrue(self.takes[1]['status'].startswith('Estimated'))

    def test_roll_matches_require_separation_and_agreement(self):
        chat = [dict(ms=20000+i*100000, text='Stealth 17') for i in range(3)]
        cues = [(12+i*100,i+1,dict(text='Seventeen for stealth')) for i in range(3)]
        align(self.takes, self.start, chat, cues)
        self.assertEqual(len(self.takes[0]['anchors']), 3)
        self.assertTrue(self.takes[0]['status'].startswith('Approximate'))
        cues[-1] = (226,3,dict(text='Stealth seventeen'))
        align(self.takes, self.start, chat, cues)
        self.assertIn('drift', self.takes[0]['status'])
        cues.append((227,4,dict(text='Stealth seventeen')))
        align(self.takes, self.start, chat, cues)
        self.assertEqual(len(self.takes[0]['anchors']), 2)
        self.assertTrue(self.takes[0]['status'].startswith('Estimated'))

    def test_cli_selects_capture_and_maps_events_without_manual_start(self):
        project = self.root / 'test.band'
        alt = project / 'Alternatives' / '000'
        alt.mkdir(parents=True)
        (project / 'Media').mkdir()
        active = ['a.wav','b.wav']
        (alt / 'MetaData.plist').write_bytes(plistlib.dumps(dict(AudioFiles=active,UnusedAudioFiles=['missing.wav'])))
        for name in active:
            path = project / 'Media' / name
            with wave.open(str(path), 'wb') as wav:
                wav.setparams((1, 2, 8000, 0, 'NONE', ''))
                wav.writeframes(bytes(80000))
            stat = path.stat()
            end = getattr(stat,'st_birthtime',stat.st_mtime)+5
            os.utime(path,(end,end))
        take, = recording(project)
        self.assertEqual(take['duration'], 5)
        def iso(delta):
            return datetime.fromtimestamp(take['start']+delta,timezone.utc).isoformat()
        for name, offset in [('other',100),('game',0)]:
            folder = self.root / ('Tablelight-'+name)
            folder.mkdir()
            (folder/'session.json').write_text(json.dumps(dict(started=iso(offset-1),ended=iso(offset+8))))
        (folder/'chat.jsonl').write_text(json.dumps(dict(text='A roll',ms=2000,at=iso(1))))
        (folder/'timeline.jsonl').write_text(json.dumps(dict(ms=3000,frame='frames/3000.webp')))
        (folder/'frames').mkdir()
        (folder/'frames/3000.webp').write_bytes(b'frame')
        (folder/'map-4000.webm').write_bytes(b'video')
        raw = self.root/'raw.jsonl.gz'
        with gzip.open(raw,'wt') as out:
            out.write(json.dumps(dict(start=1.2,text='A roll')))
        cmd = [sys.executable, str(RULES/'tablelight.py'),str(self.root),'--recording',str(project),'--transcript',str(raw)]
        for _ in range(2):
            subprocess.run(cmd,check=True,capture_output=True)
        data = json.loads((folder/'sync.json').read_text())
        self.assertEqual([(e['kind'],e['match']['audioMs']) for e in data['events']],
                         [('chat',1000),('map',2000),('video',3000)])
        self.assertEqual(data['events'][0]['match']['cue'],1)
        self.assertIn('audio 00:00:02', (folder/'evidence.md').read_text())
        self.assertFalse((self.root/'Tablelight-other/sync.json').exists())
        subprocess.run([sys.executable,str(RULES/'tablelight.py'),str(folder)],check=True,capture_output=True)
        self.assertIn('audio 00:00:02', (folder/'evidence.md').read_text())

    def test_markdown_clocks_and_mismatched_timestamps(self):
        path = self.root/'test.md'
        path.write_text('**[0:00:01.200 to 0:00:03.300]** Hello\n**Player [1:02]**\n\nAnswer')
        self.assertEqual([c[0] for c in transcript(path,80)],[1.2,62])
        with self.assertRaises(ValueError):
            transcript(path,30)
