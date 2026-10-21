"""v0.10: explicitly reviewed vocal segmentation, without changing lyrics text.

Japanese: caller supplies an exact kana reading for the selected source span.
English: caller supplies manually syllabified tokens (e.g. ['beau','ti','ful']).
Pronunciation is advisory; these functions never assign note timings.
"""
import unicodedata
from ostf_syllables import SegmentationError,commit_phrase_units

SMALL=set('ゃゅょぁぃぅぇぉゎャュョァィゥェォヮ')

def japanese_mora(reading):
    if not isinstance(reading,str) or not reading:raise SegmentationError('nonempty Japanese reading required')
    if unicodedata.normalize('NFC',reading)!=reading:raise SegmentationError('normalize Japanese reading to NFC first')
    units=[]
    for c in reading:
        if not ('\u3040'<=c<='\u30ff') and c!='ー':raise SegmentationError('kana reading required; resolve kanji before splitting')
        if c in SMALL:
            if not units or units[-1][-1] in SMALL or units[-1][-1]=='っ':raise SegmentationError('small kana without valid base')
            units[-1]+=c
        else:units.append(c)
    return units

def reviewed_word_units(text, *, language, reading=None, syllables=None, start_offset=0):
    """One orthographic source span, potentially many phonetic units.
    All units refer to the SAME text span: they are pronunciation guidance,
    not OSTF lyric units. Their note mapping is an explicit future operation.
    """
    if not isinstance(text,str) or not text:raise SegmentationError('source text required')
    if type(start_offset)!=int or start_offset<0:raise SegmentationError('invalid offset')
    if language=='ja':
        parts=japanese_mora(reading)
    elif language=='en':
        if not isinstance(syllables,list) or not syllables or not all(isinstance(s,str) and s.strip() for s in syllables):raise SegmentationError('explicit syllable list required')
        if ''.join(syllables).casefold().replace('’',"'")!=text.casefold().replace('’',"'"):
            raise SegmentationError('syllables must reconstruct source spelling')
        parts=syllables
    else:raise SegmentationError('unsupported language')
    return {'text':text,'startOffset':start_offset,'endOffset':start_offset+len(text),'language':language,'pronunciationUnits':parts,'reviewed':True}
