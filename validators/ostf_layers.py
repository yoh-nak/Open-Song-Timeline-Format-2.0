"""OSTF 2.0 draft v0.4: optional melody clip groups, safe layer projections.
Requires prior draft.1 core. No mutation of the source document.
"""
import copy
from ostf_tool import validate

class LayerError(ValueError): pass

def validate_v04(song):
    errors=list(validate(song))
    used=set()
    ids={o['id'] for tr in song.get('melodies',[]) for o in tr.get('notes',[])}
    other_ids={x['id'] for x in song.get('harmony',[])}
    other_ids.update(x['id'] for x in song.get('timeline',{}).get('sections',[]))
    other_ids.update(x['id'] for x in song.get('melodies',[]))
    for group in ('documents','phrases','units','alignments'):
        other_ids.update(x['id'] for x in song.get('lyrics',{}).get(group,[]))
    other_ids.update(ids)
    for tr in song.get('melodies',[]):
        track_notes={n['id']:n for n in tr.get('notes',[])}
        occupied=set()
        for c in tr.get('clips',[]):
            name=c.get('id')
            if not isinstance(name,str) or not name or name in other_ids or name in used:
                errors.append('melody clip id missing or duplicated: '+str(name))
            used.add(name)
            s=c.get('start'); d=c.get('duration')
            if type(s)!=int or s<0 or type(d)!=int or d<=0:
                errors.append('invalid melody clip interval: '+str(name));continue
            notes=c.get('noteIds')
            if not isinstance(notes,list) or len(set(notes))!=len(notes):
                errors.append('invalid noteIds list: '+str(name));continue
            for nid in notes:
                if nid not in track_notes:
                    errors.append('missing or cross-track note '+str(nid)+' in '+str(name));continue
                if nid in occupied: errors.append('note in multiple clips: '+nid)
                occupied.add(nid)
                n=track_notes[nid]
                if n['start']<s or n['start']+n['duration']>s+d:
                    errors.append('note outside clip '+str(nid))
        clips=sorted(tr.get('clips',[]),key=lambda x:x.get('start',0))
        for a,b in zip(clips, clips[1:]):
            if type(a.get('start'))==int and type(a.get('duration'))==int and type(b.get('start'))==int and a['start']+a['duration']>b['start']:
                errors.append('overlapping melody clips on '+tr.get('id','?'))
    from ostf_vocal import vocal_errors
    errors.extend(vocal_errors(song))
    return errors

def add_melody_clip(song, track_id, clip_id, start, duration, note_ids):
    result=copy.deepcopy(song)
    tr=next((t for t in result.get('melodies',[]) if t['id']==track_id),None)
    if tr is None:raise LayerError('unknown melody track')
    tr.setdefault('clips',[]).append({'id':clip_id,'start':start,'duration':duration,'noteIds':list(note_ids)})
    tr['clips'].sort(key=lambda x:x['start'])
    errors=validate_v04(result)
    if errors:raise LayerError('; '.join(errors))
    return result

def export_ostf_layers(song, include_harmony=True, include_melody=True, include_lyrics=True, include_note_profiles=True):
    """Create a stand-alone OSTF copy and drop invalid cross-layer references.
    Structure is mandatory. No on-disk save is performed.
    """
    errors=validate_v04(song)
    if errors:raise LayerError('input invalid: '+'; '.join(errors))
    data=copy.deepcopy(song)
    if not include_harmony:data['harmony']=[]
    elif not include_note_profiles:
        for c in data['harmony']:c.pop('noteProfile',None)
    if not include_melody:data['melodies']=[]
    if not include_lyrics:data['lyrics']={'documents':[],'phrases':[],'units':[],'alignments':[],'vocalUnits':[]}
    elif not include_melody:
        # Keep canonical lyrics and phrase timing, discard note-dependent mappings.
        data['lyrics']['alignments']=[]
        for v in data['lyrics'].get('vocalUnits',[]):v['assignments']=[]
    if not include_harmony:
        for phrase in data['lyrics'].get('phrases',[]):phrase.pop('anchorChordId',None)
    # Unknown vendor extensions may refer to removed layers: omit from partial exports
    # and keep them only in complete exports (non-destructive original remains untouched).
    if not (include_harmony and include_melody and include_lyrics and include_note_profiles):
        data.pop('extensions',None)
        for chord in data['harmony']:chord.pop('extensions',None)
        for tr in data['melodies']:tr.pop('extensions',None)
    errors=validate_v04(data)
    if errors:raise LayerError('export invalid: '+'; '.join(errors))
    return data
