"""Draft v0.11: reviewed pronunciation subunits attached to canonical lyric units.
Canonical lyric text and legacy alignments stay authoritative; these are
optional finer-grained singing assignments, never automatically inferred.
"""
import copy
from ostf_languages import validate_language_tag, validate_vocal_metadata
from ostf_pronunciation import japanese_mora

class VocalError(ValueError): pass

def vocal_errors(song):
    ly=song.get('lyrics',{})
    units={u['id']:u for u in ly.get('units',[])}
    notes={n['id']: (tr['id'],n) for tr in song.get('melodies',[]) for n in tr.get('notes',[])}
    aligned={a['unitId']:set(a['noteIds']) for a in ly.get('alignments',[])}
    used_ids={obj['id'] for group in ('documents','phrases','units','alignments') for obj in ly.get(group,[])}
    used_ids.update(notes)
    used_ids.update(c['id'] for c in song.get('harmony',[]))
    used_ids.update(s['id'] for s in song.get('timeline',{}).get('sections',[]))
    used_ids.update(tr['id'] for tr in song.get('melodies',[]))
    used_ids.update(c['id'] for tr in song.get('melodies',[]) for c in tr.get('clips',[]))
    errors=[]; seen_units=set(); seen_notes=set()
    for item in ly.get('vocalUnits',[]):
        uid=item.get('unitId'); ident=item.get('id'); seq=item.get('syllables'); assignments=item.get('assignments',[])
        if uid not in units:errors.append('vocal unit references unknown lyric unit: '+str(uid));continue
        if uid in seen_units:errors.append('duplicate vocal unit for '+uid)
        seen_units.add(uid)
        if not isinstance(ident,str) or not ident or ident in used_ids: errors.append('vocal unit id collision: '+str(ident))
        used_ids.add(ident)
        if not validate_language_tag(item.get('language')):errors.append('invalid BCP 47 language tag: '+str(uid))
        errors.extend(validate_vocal_metadata(item,uid))
        if 'vocalText' in item and (not isinstance(item['vocalText'],str) or not item['vocalText']): errors.append('invalid vocalText: '+str(uid))
        if not isinstance(seq,list) or not seq or not all(isinstance(s,str) and s for s in seq):errors.append('invalid syllables: '+str(uid));continue
        if item.get('language','').split('-')[0].lower()=='ja':
            try:
                if japanese_mora(item.get('reading'))!=seq:errors.append('Japanese mora do not match reading: '+uid)
            except (ValueError,TypeError):errors.append('invalid Japanese reading: '+uid)
        elif item.get('language','').split('-')[0].lower()=='en' and ''.join(seq).casefold().replace('’',"'")!=item.get('vocalText',units[uid]['text']).casefold().replace('’',"'"):
            errors.append('English syllables do not reconstruct source: '+uid)
        if not isinstance(assignments,list):errors.append('invalid assignments: '+uid);continue
        used_indices=set(); last_tick=-1
        for a in assignments:
            index=a.get('index'); ids=a.get('noteIds')
            if type(index)!=int or index<0 or index>=len(seq) or index in used_indices:errors.append('invalid/repeated syllable index: '+uid);continue
            used_indices.add(index)
            if not isinstance(ids,list) or not ids or len(ids)!=len(set(ids)) or any(n not in notes for n in ids):errors.append('invalid noteIds: '+uid);continue
            tracks={notes[n][0] for n in ids}
            if len(tracks)!=1:errors.append('cross-track vocal assignment: '+uid)
            starts=[notes[n][1]['start'] for n in ids]
            if starts!=sorted(starts) or starts[0]<last_tick:errors.append('out-of-order vocal assignment: '+uid)
            last_tick=starts[-1]
            if any(n in seen_notes for n in ids):errors.append('vocal note claimed twice: '+uid)
            seen_notes.update(ids)
            if uid in aligned and not set(ids).issubset(aligned[uid]):errors.append('vocal notes outside canonical alignment: '+uid)
    return errors

def set_vocal_units(song,unit_id,*,language,reading=None,syllables=None,assignments=None,segmentation=None,phonetic_alphabet=None,text_direction=None,vocal_text=None):
    from ostf_layers import validate_v04
    if validate_v04(song):raise VocalError('invalid source: '+'; '.join(validate_v04(song)))
    unit=next((u for u in song['lyrics']['units'] if u['id']==unit_id),None)
    if unit is None:raise VocalError('unknown lyric unit')
    if not validate_language_tag(language):raise VocalError('invalid BCP 47 language tag')
    if language.split('-')[0].lower()=='ja':
        try:parts=japanese_mora(reading)
        except (TypeError,ValueError) as e:raise VocalError(str(e)) from e
    elif language.split('-')[0].lower()=='en':
        if not isinstance(syllables,list) or not syllables or not all(isinstance(s,str) and s for s in syllables):raise VocalError('reviewed English syllables required')
        parts=list(syllables)
    else:
        if not isinstance(syllables,list) or not syllables or not all(isinstance(x,str) and x for x in syllables):raise VocalError('explicit reviewed vocal units required for this language')
        parts=list(syllables)
    result=copy.deepcopy(song)
    items=result['lyrics'].setdefault('vocalUnits',[])
    old=next((x for x in items if x['unitId']==unit_id),None)
    items[:]=[x for x in items if x['unitId']!=unit_id]
    obj={'id':old['id'] if old else 'vocal_'+unit_id,'unitId':unit_id,'language':language,'reading':reading if language.split('-')[0].lower()=='ja' else reading,'syllables':parts,'assignments':copy.deepcopy(assignments or [])}
    if vocal_text is not None:obj['vocalText']=vocal_text
    elif old and 'vocalText' in old:obj['vocalText']=old['vocalText']
    if segmentation is not None:obj['segmentation']=segmentation
    if phonetic_alphabet is not None:obj['phoneticAlphabet']=phonetic_alphabet
    if text_direction is not None:obj['textDirection']=text_direction
    items.append(obj)
    errors=validate_v04(result)
    if errors:raise VocalError('; '.join(errors))
    return result

def vocal_cues(song):
    from ostf_layers import validate_v04
    errors=validate_v04(song)
    if errors:raise VocalError('; '.join(errors))
    notes={n['id']:n for tr in song.get('melodies',[]) for n in tr['notes']}
    cues=[]
    for v in song['lyrics'].get('vocalUnits',[]):
        for a in v['assignments']:
            for i,nid in enumerate(a['noteIds']):
                cues.append({'tick':notes[nid]['start'],'unitId':v['unitId'],'vocalId':v['id'],'syllableIndex':a['index'],'syllable':v['syllables'][a['index']],'noteId':nid,'continuation':i>0})
    return sorted(cues,key=lambda e:(e['tick'],e['vocalId'],e['syllableIndex']))
