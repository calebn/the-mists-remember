#!/usr/bin/env python3
"""Build a private reading aid from a Tablelight session directory."""
import argparse
import wave
import plistlib
if __package__:
    from .tablelight_sync import align, recording, transcript
else:
    from tablelight_sync import align, recording, transcript
from bisect import bisect_left
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import quote


def clean(value):
    return re.sub(r'[\x00-\x1f\x7f]', ' ', str(value)).replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]').replace('<', '&lt;').replace('>', '&gt;')


def instant(value):
    date = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if date.utcoffset() is None:
        raise ValueError('timestamps must include a timezone')
    return date


def stamp(ms):
    seconds = max(0, int(ms) // 1000)
    return f'{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}'


def safe_file(root, name, pattern):
    if not isinstance(name, str) or not re.fullmatch(pattern, name):
        return None
    path = root / name
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
        return None
    return quote(name, safe='/')


def read_json(root, name, default, gaps):
    try:
        path = root / name
        if path.is_symlink():
            raise ValueError('symlink')
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        gaps.append(f'{name}: unavailable or invalid ({type(exc).__name__})')
        return default


def rows(root, name, gaps):
    result = read_part(root, name, gaps)
    stem = Path(name).stem
    parts = sorted(p.name for p in root.glob(f'{stem}-*.jsonl') if re.fullmatch(rf'{stem}-[0-9]{{6}}\.jsonl', p.name))
    for number, part in enumerate(parts, 1):
        if part != f'{stem}-{number:06d}.jsonl':
            gaps.append(f'Check missing parts before {part}')
        result.extend(read_part(root, part, gaps))
    return result


def read_part(root, name, gaps):
    try:
        path = root / name
        if path.is_symlink():
            raise ValueError('symlink')
        lines = path.read_text(encoding='utf-8').rstrip('\n').split('\n')
    except (OSError, ValueError) as exc:
        gaps.append(f'{name}: unavailable ({type(exc).__name__})')
        return []
    result = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or not isinstance(row.get('ms'), (int, float)) or isinstance(row['ms'], bool) or not 0 <= row['ms'] < 1e12:
                raise ValueError('invalid row')
            result.append(row)
        except (ValueError, TypeError):
            gaps.append(f'{name}: invalid row {number}')
    return result


def generate(root, audio, takes=None, cues=(), report=None):
    gaps = []
    session = read_json(root, 'session.json', {}, gaps)
    if not isinstance(session, dict):
        session = {}
        gaps.append('session.json: expected an object')
    for gap in session.get('gaps', []) if isinstance(session.get('gaps'), list) else []:
        if isinstance(gap, dict):
            gaps.append(f"{gap.get('at')} {gap.get('reason')}")
    if not session.get('ended'):
        gaps.append('Session did not finish or is still running')
    chat = rows(root, 'chat.jsonl', gaps)
    frames = rows(root, 'timeline.jsonl', gaps)
    assets = read_json(root, 'assets.json', {}, gaps)
    output = ['# Tablelight evidence', '', f"Session started: {clean(session.get('started', 'unknown'))}", f"Session ended: {clean(session.get('ended') or 'unknown or still recording')}", '', '## Chat and nearby map frames', '']
    locate = None
    if takes:
        locate = align(takes, instant(session['started']), chat, cues)
        report.update(version=1, clock='Joined raw takes, offsets in milliseconds', takes=takes, events=[])
        summary = ['## Recording clock', '', 'Times are approximate. Chat arrival and spoken reactions can differ. Cue numbers refer to the supplied transcript in source order.', '']
        for number, take in enumerate(takes, 1):
            summary.append(f"- Take {number} starts {take['started']} at audio {stamp(take['audio']*1000)}. {take['status']} ({len(take['anchors'])} separated matches).")
            for anchor in take['anchors']:
                summary.append(f"  - Table {stamp(anchor['sessionMs'])}, cue {anchor['cue']}, speech minus predicted time {anchor['residualSeconds']:+.2f} s")
            if not take['status'].startswith('Approximate'):
                gaps.append(f"Take {number} sync is provisional. {take['status']}.")
        output[-2:-2] = summary + ['']

    def timing(kind, ms, source):
        if not locate:
            return ''
        match = locate(ms)
        report['events'].append(dict(kind=kind, source=source, sessionMs=ms, match=match))
        if not match:
            return ' (outside recording or during pause)'
        label = f"audio {stamp(match['audioMs'])}, take {match['take']}"
        if 'cue' in match:
            label += f", nearby cue {match['cue']} at {stamp(match['cueMs'])}"
        return f' ({label})'

    if not chat:
        output.append('No chat captured.')
    valid_frames = []
    for frame in frames:
        link = safe_file(root, frame.get('frame'), r'frames/\d+\.webp')
        if link:
            valid_frames.append((frame, link))
        elif frame.get('frame'):
            gaps.append(f"Missing or unsafe frame at {stamp(frame['ms'])}")
    valid_frames.sort(key=lambda item: item[0]['ms'])
    times = [frame['ms'] for frame, _ in valid_frames]
    for row in sorted(chat, key=lambda r: r['ms']):
        line = f"- **{stamp(row['ms'])} {clean(row.get('speaker', 'Unknown'))}:** {clean(row.get('text', ''))}"
        line += timing('chat', row['ms'], row.get('id'))
        if audio:
            try:
                delta = (instant(row['at']) - audio).total_seconds()
                line += f' (audio {stamp(delta * 1000)})' if delta >= 0 else ' (before audio start)'
            except (KeyError, ValueError, TypeError, AttributeError):
                line += ' (audio time unavailable)'
        if valid_frames:
            index = bisect_left(times, row['ms'])
            nearby = valid_frames[max(0, index-1):index+1]
            frame, link = min(nearby, key=lambda item: abs(item[0]['ms'] - row['ms']))
            line += f" — [nearest map {stamp(frame['ms'])}]({link})"
        else:
            line += ' — map frame unavailable'
        output.append(line)
    output += ['', '## Map changes', '']
    for frame, link in sorted(valid_frames, key=lambda pair: pair[0]['ms']):
        output.append(f"- [{stamp(frame['ms'])}]({link}) {clean(frame.get('reason', 'Frame'))} {clean(frame.get('positions') or '')}{timing('map',frame['ms'],link)}")
    if not valid_frames:
        gaps.append('No usable map frames')
    videos = []
    for path in root.glob('map-*.webm'):
        if safe_file(root, path.name, r'map-[0-9]+\.webm'):
            if path.stat().st_size:
                videos.append((int(path.stem[4:]), path.name))
            else:
                gaps.append(f'Unfinished video part {path.name}')
    if videos:
        output += ['', '## Map video by session time', '']
        output.extend(f"- [{stamp(ms)}]({name}){timing('video',ms,name)}" for ms, name in sorted(videos))
    output += ['', '## Asset reference index', '', 'Requests may predate play. Check the player view before using any detail.', '']
    entries = assets.get('assets', []) if isinstance(assets, dict) else []
    if not isinstance(entries, list):
        entries = []
        gaps.append('assets.json: invalid asset list')
    if not entries:
        output.append('No assets indexed.')
    animations = {}
    for asset in entries:
        if not isinstance(asset, dict):
            gaps.append('assets.json: invalid asset entry')
            continue
        link = safe_file(root, asset.get('filename'), r'[a-f0-9]{64}\.(?:jpg|jpeg|png|webp|gif|apng|webm|mp4)')
        label = clean(asset.get('id', 'unknown'))
        if link and asset.get('animated') is True:
            animations[link] = label
        when = clean(asset.get('seenAt', 'unknown time'))
        output.append(f'- [{label}]({link}) requested {when}' if link else f'- {label}: file unavailable or unsafe')
    if (root / 'effects.jsonl').is_file():
        effects = rows(root, 'effects.jsonl', gaps)
        if effects:
            output += ['', '## Estimated animation positions', '', 'Check the screenshot. Each row is a visual estimate in screenshot pixels from the upper left. Repeated matches may show the same use.', '']
        for effect in sorted(effects, key=lambda row: row['ms']):
            filename = effect.get('filename')
            frame = safe_file(root, effect.get('frame'), r'frames/\d+\.webp')
            box = effect.get('boxXYWH')
            if (not isinstance(filename, str) or filename not in animations or not frame or
                    not isinstance(box, list) or len(box) != 4 or
                    any(type(n) is not int or n < 0 for n in box)):
                gaps.append('Invalid animation observation or missing file')
                continue
            ms = effect['ms']
            output.append(f"- [{stamp(ms)}]({frame}) [{animations[filename]}]({filename}) at x={box[0]}, y={box[1]}, {box[2]} × {box[3]}{timing('effect', ms, filename)}")
    output += ['', '## Capture gaps', '']
    if gaps:
        output.extend(f'- {clean(gap)}' for gap in gaps)
    else:
        output.append('No missing input files or invalid rows detected. Capture completeness is not verified.')
    if report:
        report['events'].sort(key=lambda e:e['sessionMs'])
        report['gaps'] = gaps
    return '\n'.join(output) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path, default=Path.home() / 'Downloads')
    parser.add_argument('--list', action='store_true', help='List session clocks without reading chat or writing evidence')
    parser.add_argument('--recording', type=Path, help='GarageBand project containing original recordings')
    parser.add_argument('--transcript', type=Path, help='Joined raw Whisper JSON, JSONL, JSONL.GZ or timed Markdown')
    parser.add_argument('--audio-start', help='Audio recording start timestamp, ISO 8601 with timezone')
    args = parser.parse_args()
    try:
        if args.transcript and not args.recording:
            raise ValueError('--transcript requires --recording')
        if args.audio_start and args.recording:
            raise ValueError('Use either --recording or --audio-start')
        takes = recording(args.recording) if args.recording else None
        audio = instant(args.audio_start) if args.audio_start else None
        path = args.directory.expanduser().resolve(strict=True)
        if not path.is_dir():
            raise ValueError('directory is not a directory')
        candidates = [path]
        if not (path / 'session.json').is_file() and not path.name.startswith('Tablelight-'):
            roots = [path]
            if (path / 'Tablelight').is_dir() and not (path / 'Tablelight').is_symlink():
                roots.append(path / 'Tablelight')
            candidates = sorted(p for root in roots for p in root.glob('Tablelight-*') if p.is_dir() and not p.is_symlink())
        if takes:
            matching = []
            for candidate in candidates:
                info = read_json(candidate, 'session.json', {}, [])
                try:
                    start = instant(info['started']).timestamp()
                    end = instant(info['ended']).timestamp() if info.get('ended') else start
                except (KeyError, TypeError, ValueError, AttributeError):
                    continue
                if any(t['start'] <= end and t['start']+t['duration'] > start for t in takes):
                    matching.append(candidate)
            candidates = matching
        if args.list:
            for candidate in candidates:
                info = read_json(candidate, 'session.json', {}, [])
                if isinstance(info, dict):
                    print(info.get('started') or '?', info.get('ended') or '?', candidate, sep='\t')
            return
        if len(candidates) != 1:
            raise ValueError(f'found {len(candidates)} sessions in {path}. Use --list and pass the matching session directory.')
        path = candidates[0].resolve()
        target = path / 'evidence.md'
        if not takes and (path / 'sync.json').exists():
            target = path / 'capture-only.md'
        if target.is_symlink():
            raise ValueError(f'{target.name} must not be a symlink')
        cues = transcript(args.transcript.expanduser(), sum(t['duration'] for t in takes)) if args.transcript else []
        report = {}
        evidence = generate(path, audio, takes, cues, report)
        if takes:
            sync = path / 'sync.json'
            if sync.is_symlink():
                raise ValueError('sync.json must not be a symlink')
            report['transcript'] = args.transcript.name if args.transcript else None
            report['cueCount'] = len(cues)
            sync.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
            print(f'Wrote {sync}')
            for i, take in enumerate(takes, 1):
                print(f"Take {i}: {take['status']} ({len(take['anchors'])} separated matches)")
        target.write_text(evidence, encoding='utf-8')
        print(f'Wrote {target}')
    except (OSError, ValueError, KeyError, TypeError, wave.Error, EOFError, plistlib.InvalidFileException) as exc:
        parser.exit(1, f'error: {exc}\n')


if __name__ == '__main__':
    main()
