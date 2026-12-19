"""Map a Tablelight session to unedited GarageBand takes joined in recording order."""
from bisect import bisect_left
from datetime import datetime, timezone
import gzip
import json
import math
import plistlib
import re
from statistics import median
import wave


def recording(project):
    project = project.expanduser().resolve(strict=True)
    manifests = list(project.glob('Alternatives/*/MetaData.plist'))
    if len(manifests) != 1:
        raise ValueError('Expected one saved GarageBand alternative. Check the active takes before syncing.')
    names = plistlib.loads(manifests[0].read_bytes()).get('AudioFiles', [])
    media = (project / 'Media').resolve()
    tracks = []
    for name in names:
        path = (media / name).resolve(strict=True)
        if not path.is_relative_to(media) or path.suffix.lower() != '.wav':
            raise ValueError('Expected active WAV tracks inside the project media folder.')
        with wave.open(str(path)) as wav:
            duration = wav.getnframes() / wav.getframerate()
        stat = path.stat()
        inferred = stat.st_mtime - duration
        birth = getattr(stat, 'st_birthtime', None)
        # Original files are opened at record start and finalized near the end.
        if birth is not None and abs(birth - inferred) > 10:
            raise ValueError('File creation and duration disagree. Check for copied or edited audio.')
        tracks.append((birth if birth is not None else inferred, duration, path.name, inferred))
    if not tracks:
        raise ValueError('No active GarageBand WAV files.')
    takes = []
    for start, duration, name, inferred in sorted(tracks):
        if takes and abs(start - takes[-1]['start']) <= 1:
            if abs(duration - takes[-1]['duration']) > 0.05:
                raise ValueError('Simultaneous tracks have unequal durations. Check stem alignment.')
        else:
            if takes and start < takes[-1]['start'] + takes[-1]['duration']:
                raise ValueError('Overlapping GarageBand takes require a checked source clock.')
            takes.append(dict(start=start, duration=duration, audio=sum(t['duration'] for t in takes),
                              files=[], clockDifference=0))
        take = takes[-1]
        take['files'].append(name)
        take['clockDifference'] = round(max(take['clockDifference'], abs(start-inferred)), 3)
    return takes


def seconds(value):
    fields = value.split(':')
    return sum(float(field)*60**n for n,field in enumerate(reversed(fields)))


def transcript(path, duration):
    if not path:
        return []
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8-sig') as file:
        if path.suffix == '.md':
            source = []
            for line in file:
                match = re.match(r'\*\*[^[]*\[([\d:.]+)(?: to ([\d:.]+))?\]\*\*\s*(.*)', line)
                if match:
                    start, end, text = match.groups()
                    source.append(dict(start=seconds(start), text=text))
                elif source and line.strip() and not line.startswith('#'):
                    source[-1]['text'] += ' ' + line.strip()
        elif '.jsonl' in path.suffixes:
            source = [json.loads(line) for line in file if line.strip()]
        else:
            data = json.load(file)
            source = data['segments'] if isinstance(data, dict) else data
    cues = []
    for i, segment in enumerate(source, 1):
        start = float(segment['start'])
        if not math.isfinite(start) or start < 0 or start > duration+1 or (cues and start < cues[-1][0]):
            raise ValueError('Transcript timestamps do not fit the joined source clock.')
        cues.append((start, i, segment))
    if not cues:
        raise ValueError('No timed transcript cues found.')
    return cues


NUMBERS = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
NUMBER = {word: str(i) for i, word in enumerate(NUMBERS)}


def tokens(text):
    return [NUMBER.get(w, w) for w in re.findall(r'[a-z]+|\d+', text.lower())]


def anchors(chat, cues, take):
    # Compare distinctive phrases or a named check plus its result. A bare roll is ambiguous.
    words = []
    for start, index, segment in cues:
        for word in segment.get('words') or [dict(word=segment['text'], start=start)]:
            at = float(word['start'])
            if take['audio'] <= at < take['audio'] + take['duration']:
                words.extend((at, token, index) for token in tokens(word['word']))
    words.sort(key=lambda w:w[0])
    times = [w[0] for w in words]
    matches = []
    for row in sorted(chat, key=lambda r:r['ms']):
        local = (row['ms']-take['sessionMs'])/1000
        if not 0 <= local < take['duration']:
            continue
        expected = take['audio']+local
        window = words[bisect_left(times, expected-30):bisect_left(times, expected+30)]
        terms = tokens(str(row.get('text','')))
        if not window or not terms:
            continue
        hits = []
        distinct = len(set(terms))
        if distinct >= 3 and (any(len(t)>=4 for t in terms) or (len(terms)>=6 and distinct>=4)):
            spoken = [w[1] for w in window]
            hits = [word for j,word in enumerate(window) if spoken[j:j+len(terms)] == terms]
        skills = set(terms).intersection('initiative stealth perception athletics arcana insight survival persuasion deception investigation intimidation acrobatics history religion medicine nature performance'.split())
        numbers = {t for t in terms if t.isdigit() and len(t)<=2 and 1 <= int(t) <= 40}
        if not hits and len(skills)==1 and len(numbers)==1:
            hits = [w for w in window if w[1] in numbers and any(abs(v[0]-w[0])<=6 and v[1] in skills for v in window)]
        if len(hits)!=1:
            continue
        at, _, index = hits[0]
        if matches and (row['ms']-matches[-1]['sessionMs']<30000 or at-matches[-1]['speechSeconds']<30):
            continue
        matches.append(dict(sessionMs=row['ms'], speechSeconds=at, cue=index, residualSeconds=round(at-expected,3)))
    return matches


def align(takes, started, chat, cues):
    for take in takes:
        take['sessionMs'] = round((take['start']-started.timestamp())*1000)
        take['started'] = datetime.fromtimestamp(take['start'], timezone.utc).isoformat()
        take['anchors'] = anchors(chat, cues, take)
        offsets = [a['residualSeconds'] for a in take['anchors']]
        take['status'] = 'Estimated from file clocks'
        if len(offsets) < 3:
            continue
        span = take['anchors'][-1]['speechSeconds'] - take['anchors'][0]['speechSeconds']
        if max(offsets)-min(offsets)>8 or abs(median(offsets))>10:
            take['status'] = 'Needs review for drift or conflicting cues'
        elif span >= take['duration']/3:
            take['status'] = 'Approximate, supported by shared cues'
    cue_times = [c[0] for c in cues]

    def locate(ms):
        for number, take in enumerate(takes, 1):
            local = (ms-take['sessionMs'])/1000
            if 0 <= local < take['duration']:
                audio = take['audio']+local
                result = dict(take=number, audioMs=round(audio*1000), takeMs=round(local*1000))
                i = bisect_left(cue_times, audio)
                nearby = [c for c in cues[max(0,i-1):i+1] if take['audio'] <= c[0] < take['audio']+take['duration']]
                if nearby:
                    at, index, _ = min(nearby, key=lambda c:abs(c[0]-audio))
                    if abs(at-audio)<=30:
                        result.update(cue=index,cueMs=round(at*1000))
                return result
        return None
    return locate
