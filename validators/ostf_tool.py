#!/usr/bin/env python3
"""OSTF 2.0 draft.1 validation and best-effort legacy import; stdlib only."""
import argparse, json, re, sys
from pathlib import Path
PPQ = 960

def meter_ticks(n, d):
    if not isinstance(n,int) or not isinstance(d,int) or n<1 or d<1 or d&(d-1) or PPQ*4*n%d:
        raise ValueError('invalid meter')
    return PPQ*4*n//d

def validate(doc):
    errors=[]; seen=set(); objects={}; all_notes={}; phrase_map={}; docs={}
    def err(p,m): errors.append(f'{p}: {m}')
    def objid(o,p):
        if not isinstance(o,dict): err(p,'expected object'); return None
        i=o.get('id')
        if not isinstance(i,str) or not i: err(p,'missing id'); return None
        if i in seen: err(p,f'duplicate id {i}')
        seen.add(i); objects[i]=o; return i
    def time(o,p):
        if not isinstance(o.get('start'),int) or o['start']<0: err(p,'start must be nonnegative int'); return None
        if not isinstance(o.get('duration'),int) or o['duration']<=0: err(p,'duration must be positive int'); return None
        return o['start'], o['start']+o['duration']
    if doc.get('format')!='OSTF' or doc.get('version')!='2.0.0' or doc.get('ppq')!=PPQ: err('header','expected OSTF 2.0.0, ppq 960')
    if not isinstance(doc.get('song'),dict):err('song','required object')
    timeline=doc.get('timeline',{}); ms=timeline.get('meterChanges',[]); ts=timeline.get('tempoChanges',[])
    for label,changes in [('meterChanges',ms),('tempoChanges',ts)]:
        if not isinstance(changes,list) or not changes: err(label,'requires event at 0'); continue
        prev=-1
        for j,x in enumerate(changes):
            p=f'{label}[{j}]'; at=x.get('at')
            if not isinstance(at,int) or at<=prev:err(p,'positions must increase as integers'); continue
            if j==0 and at!=0:err(p,'first event must be at 0')
            prev=at
            if label=='meterChanges':
                try: meter_ticks(x.get('numerator'),x.get('denominator'))
                except (ValueError,TypeError):err(p,'invalid meter')
            elif not isinstance(x.get('bpm'),(int,float)) or x['bpm']<=0:err(p,'invalid tempo')
    if ms:
        for j in range(1,len(ms)):
            cur=ms[j]; old=ms[j-1]
            try:
                length=meter_ticks(old['numerator'],old['denominator'])
                if (cur['at']-old['at'])%length:err(f'meterChanges[{j}]','must occur at a bar boundary')
            except (KeyError,ValueError,TypeError):pass
    def series(seq,p,overlap=True):
        prev_end=-1
        if not isinstance(seq,list):err(p,'must be list');return
        for j,x in enumerate(seq):
            q=f'{p}[{j}]';objid(x,q);a=time(x,q)
            if a:
                if overlap and a[0]<prev_end:err(q,'overlap or out-of-order event')
                prev_end=max(prev_end,a[1])
    series(timeline.get('sections',[]),'timeline.sections')
    series(doc.get('harmony',[]),'harmony')
    for j,c in enumerate(doc.get('harmony',[])):
        if not isinstance(c.get('symbol'),str):err(f'harmony[{j}]','symbol must be string')
        if 'noteProfile' in c and (not isinstance(c['noteProfile'],list) or any(not isinstance(x,int) or x<0 or x>127 for x in c['noteProfile'])):err(f'harmony[{j}]','invalid noteProfile')
        if c.get('symbol')=='N.C.' and c.get('noteProfile') not in (None,[]):err(f'harmony[{j}]','N.C. must not contain noteProfile pitches')
    for i,track in enumerate(doc.get('melodies',[])):
        tid=objid(track,f'melodies[{i}]')
        if track.get('role') not in ('vocal-main','vocal-other','instrumental'):err(f'melodies[{i}]','unknown role')
        series(track.get('notes',[]),f'melodies[{i}].notes')
        for n in track.get('notes',[]):
            if isinstance(n.get('pitch'),int) and 0<=n['pitch']<=127: pass
            else:err(f'melodies[{i}]','invalid pitch')
            if n.get('id'):all_notes[n['id']]=n
    lyrics=doc.get('lyrics',{})
    for d in lyrics.get('documents',[]):
        k=objid(d,'lyrics.documents');
        if not isinstance(d.get('text'),str):err(f'document {k}','text must be string')
        if k:docs[k]=d.get('text','')
    for p in lyrics.get('phrases',[]):
        k=objid(p,'lyrics.phrases'); doc_id=p.get('documentId'); s=p.get('startOffset'); e=p.get('endOffset')
        if doc_id not in docs:err(f'phrase {k}','unknown documentId')
        elif not isinstance(s,int) or not isinstance(e,int) or not 0<=s<=e<=len(docs[doc_id]):err(f'phrase {k}','invalid code point span')
        if 'start' in p or 'duration' in p:time(p,f'phrase {k}')
        if k:phrase_map[k]=p
    units={}
    for u in lyrics.get('units',[]):
        k=objid(u,'lyrics.units');p=phrase_map.get(u.get('phraseId'))
        if not p:err(f'unit {k}','missing phrase')
        else:
            doc_text=docs.get(p['documentId'],'');s=u.get('startOffset');e=u.get('endOffset')
            if not isinstance(s,int) or not isinstance(e,int) or not p['startOffset']<=s<e<=p['endOffset']:err(f'unit {k}','span outside phrase')
            elif u.get('text')!=doc_text[s:e]:err(f'unit {k}','unit text does not match canonical text')
        if k:units[k]=u
    for a in lyrics.get('alignments',[]):
        k=objid(a,'lyrics.alignments')
        if a.get('unitId') not in units:err(f'alignment {k}','missing lyric unit')
        ids=a.get('noteIds')
        if not isinstance(ids,list) or not ids:err(f'alignment {k}','noteIds must be nonempty')
        else:
            for nid in ids:
                if nid not in all_notes:err(f'alignment {k}',f'unknown note {nid}')
            valid=[all_notes[nid]['start'] for nid in ids if nid in all_notes]
            if valid!=sorted(valid):err(f'alignment {k}','notes out of time order')
    return errors

def migrate(old):
    if not isinstance(old,dict) or not isinstance(old.get('sections'),list) or not isinstance(old.get('song'),dict):raise ValueError('expected legacy sections/song object')
    report=[]; count=0; ppq=PPQ; start=0; h=[]; sec=[]; docs=[]; phrases=[]; units=[]; align=[]; legacy_event={}; s=old['song']
    raw_meter=s.get('timeSignature','4/4');
    def parse_meter(value):
        try:
            a,b=map(int,str(value).split('/'));meter_ticks(a,b);return a,b
        except Exception:
            report.append(f'invalid meter {value!r}; fallback 4/4'); return (4,4)
    m=parse_meter(raw_meter); meters=[{'at':0,'numerator':m[0],'denominator':m[1]}]
    for si, section in enumerate(old['sections']):
        s_start=start; chosen=parse_meter(section['sectionMeter']) if section.get('sectionMeter') else m
        if chosen!=m:
            meters.append({'at':start,'numerator':chosen[0],'denominator':chosen[1]});m=chosen
        for bi,bar in enumerate(section.get('bars',[])):
            candidate=bar.get('meterChange')
            new=parse_meter(candidate) if candidate else m
            if new!=m:
                meters.append({'at':start,'numerator':new[0],'denominator':new[1]});m=new
            bar_ticks=meter_ticks(*m)
            for ei,e in enumerate(bar.get('events',[])):
                try:
                    relative=round(float(e.get('start',0))*ppq); length=round(float(e.get('duration',4))*ppq)
                    if relative<0 or length<=0: raise ValueError()
                    ident=f'chord-{si+1}-{bi+1}-{ei+1}'
                    item={'id':ident,'start':start+relative,'duration':length,'symbol':str(e.get('chord','N.C.'))}
                    if 'metadata' in e:item['extensions']={'legacy':e['metadata']}
                    # Preserve a valid v1.x note profile as a first-class v2 field.
                    # Unsupported shapes remain opaque extensions; never silently discard.
                    if 'noteProfile' in e:
                        profile=e['noteProfile']
                        if isinstance(profile,list) and all(type(n) is int and 0<=n<=127 for n in profile):
                            item['noteProfile']=profile.copy()
                        else:
                            item.setdefault('extensions',{})['legacyNoteProfileRaw']=profile
                            report.append(f'unsupported noteProfile section {si+1} bar {bi+1} event {ei+1} preserved as legacyNoteProfileRaw; manual review required')
                    # Preserve every unknown legacy chord-event option without assigning
                    # a speculative OSTF 2.0 musical meaning. Including null/false/0.
                    legacy_known={'eventId','chord','start','duration','metadata','noteProfile'}
                    extra={k:v for k,v in e.items() if k not in legacy_known}
                    if extra:
                        item.setdefault('extensions',{})['legacyChordOptionsRaw']=extra
                        report.append(f'unknown legacy chord options section {si+1} bar {bi+1} event {ei+1} preserved for manual mapping: {sorted(extra)}')
                    h.append(item)
                    if e.get('eventId'):legacy_event[e['eventId']]=item
                except (ValueError,TypeError):report.append(f'skipped invalid chord in section {si+1}, bar {bi+1}')
            start+=bar_ticks
        sid=f'section-{si+1}';sec.append({'id':sid,'name':str(section.get('name',sid)),'start':s_start,'duration':max(1,start-s_start)})
        if 'lyricsText' in section:
            lt=str(section['lyricsText'])
        else:
            lt='\n'.join(str(b.get('lyrics','')) for b in section.get('bars',[]))
        did=f'lyrics-{si+1}';docs.append({'id':did,'text':lt,'sectionId':sid})
        if lt:
            p={'id':f'phrase-{si+1}','documentId':did,'startOffset':0,'endOffset':len(lt),'start':s_start,'duration':max(1,start-s_start)}
            phrases.append(p)
        for j, a in enumerate(section.get('lyricAssignments',[])):
            ev=legacy_event.get(a.get('eventId'))
            if not ev:report.append(f'unresolved legacy assignment section {si+1} index {j}: missing chord id');continue
            l,r=a.get('start'),a.get('end')
            # Legacy assignments are character-oriented UI spans; end semantics uncertain.
            # Preserve raw values as a migration hint, do NOT assert precise unit mapping.
            report.append(f'legacy lyric assignment section {si+1} index {j} preserved as hint only (uncertain end inclusivity)')
            docs[-1].setdefault('extensions',{}).setdefault('legacyAssignments',[]).append({'start':l,'end':r,'chordId':ev['id']})
    h.sort(key=lambda x:(x['start'],x['id']))
    tempo=s.get('tempo',120)
    try: tempo=float(tempo)
    except (ValueError,TypeError):tempo=120
    out={'format':'OSTF','version':'2.0.0','ppq':ppq,'song':{'title':str(s.get('title','Untitled')),'artist':str(s.get('artist','')),'key':str(s.get('key','C'))},'timeline':{'sections':sec,'meterChanges':meters,'tempoChanges':[{'at':0,'bpm':tempo if tempo>0 else 120}]},'harmony':h,'melodies':[],'lyrics':{'documents':docs,'phrases':phrases,'units':units,'alignments':align},'extensions':{'legacyOriginalSchema':str(old.get('schema','unknown'))}}
    return out,report

def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['validate','migrate']);ap.add_argument('file');ap.add_argument('--out');args=ap.parse_args()
    doc=json.loads(Path(args.file).read_text(encoding='utf-8'))
    if args.command=='validate':
        errors=validate(doc)
        for e in errors:print('ERROR:',e)
        print('PASS' if not errors else f'FAIL ({len(errors)} errors)')
        sys.exit(bool(errors))
    new,report=migrate(doc)
    for issue in report:print('WARNING:',issue)
    errors=validate(new)
    for e in errors:print('CHECK:',e)
    out=Path(args.out or Path(args.file).with_suffix('.v2-draft.ostf'))
    out.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('WROTE',out,'validation',len(errors),'issues',len(report),'migration warnings')
    sys.exit(bool(errors))
if __name__=='__main__':main()
