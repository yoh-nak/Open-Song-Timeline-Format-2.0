"""v0.9 experimental lyric authoring. No dictionary guessing or silent edits.
Suggestions are provisional; confirmed units require literal source-text spans.
"""
import copy,re,unicodedata
from ostf_layers import validate_v04
class SegmentationError(ValueError): pass

def suggest_units(text,language='ja',reading=None):
    """Return editable pronunciation candidates; offsets are Python Unicode code points.
    Japanese KANA run => mora-ish grouping (not a phoneme lexicon), kanji =>
    unresolved reading; English => word candidates, NOT claimed syllables.
    """
    if language not in ('ja','en'):raise SegmentationError('unsupported language')
    if not isinstance(text,str):raise SegmentationError('text required')
    out=[]
    if language=='en':
        for m in re.finditer(r"[A-Za-z]+(?:[’'][A-Za-z]+)*",text):
            out.append({'startOffset':m.start(),'endOffset':m.end(),'text':m.group(),'reading':None,'status':'needs-syllables'})
        return out
    small='ゃゅょぁぃぅぇぉゎャュョァィゥェォヮ'
    for m in re.finditer(r'[^\s、。！？!?.,;:]+',text):
        part=m.group();start=m.start(); idx=0
        while idx<len(part):
            ch=part[idx];end=idx+1
            # A kana plus following small kana composes one mora-like candidate.
            if end<len(part) and part[end] in small:end+=1
            chunk=part[idx:end]
            kana=all(('\u3040'<=c<='\u30ff') or c=='ー' for c in chunk)
            out.append({'startOffset':start+idx,'endOffset':start+end,'text':chunk,'reading':chunk if kana else None,'status':'proposed' if kana else 'needs-reading'})
            idx=end
    return out

def commit_phrase_units(song,phrase_id,spans,*,replace=False):
    """Store explicitly reviewed codepoint spans, never automatically assign notes.
    Existing aligned units cannot be replaced implicitly, preserving vocal timing.
    """
    errors=validate_v04(song)
    if errors:raise SegmentationError('invalid song: '+'; '.join(errors))
    result=copy.deepcopy(song); ly=result['lyrics']
    phrase=next((p for p in ly['phrases'] if p['id']==phrase_id),None)
    if not phrase:raise SegmentationError('unknown phrase')
    doc=next(x for x in ly['documents'] if x['id']==phrase['documentId'])
    existing=[u for u in ly['units'] if u['phraseId']==phrase_id]
    if existing and not replace:raise SegmentationError('existing units; pass replace=True explicitly')
    aligned={a['unitId'] for a in ly['alignments']}
    if any(u['id'] in aligned for u in existing):raise SegmentationError('aligned units must first be explicitly unassigned')
    if not isinstance(spans,list):raise SegmentationError('spans must be list')
    used={x['id'] for x in ly['units'] if x['phraseId']!=phrase_id}
    new=[];last=phrase['startOffset']
    for i,p in enumerate(spans):
        a=p.get('startOffset');b=p.get('endOffset');r=p.get('reading');v=p.get('text')
        if type(a)!=int or type(b)!=int or not (last<=a<b<=phrase['endOffset']):raise SegmentationError('overlapping/out-of-range/unsorted span')
        if v!=doc['text'][a:b]:raise SegmentationError('unit text differs from canonical lyrics')
        if not isinstance(r,str) or not r.strip():raise SegmentationError('explicit reading required')
        ident=p.get('id',f'{phrase_id}_unit_{i+1}')
        if not isinstance(ident,str) or not ident or ident in used:raise SegmentationError('duplicate unit ID')
        used.add(ident);new.append({'id':ident,'phraseId':phrase_id,'startOffset':a,'endOffset':b,'text':v,'reading':r});last=b
    ly['units']=[u for u in ly['units'] if u['phraseId']!=phrase_id]+new
    errors=validate_v04(result)
    if errors:raise SegmentationError('invalid output: '+'; '.join(errors))
    return result
