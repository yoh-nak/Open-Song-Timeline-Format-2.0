#!/usr/bin/env node
// Independent minimal OSTF 2.0 final conformance reader. Does not call Python.
const fs=require('node:fs'); const path=require('node:path');
const ok=(b,m)=>{if(!b)throw Error(m)};
const arr=(v,m)=>{ok(Array.isArray(v),m);return v};
const id=(v,m)=>ok(typeof v==='string' && v.length>0,m);
const nat=(v,m)=>ok(Number.isInteger(v)&&v>=0,m);
const pos=(v,m)=>ok(Number.isInteger(v)&&v>0,m);
function unique(xs, label){const seen=new Set();for(const x of xs){id(x, label+' identifier');ok(!seen.has(x),'duplicate '+label+': '+x);seen.add(x)}return seen}
function validate(d){
 ok(d && typeof d==='object'&&!Array.isArray(d),'root object');
 ok(d.format==='OSTF','format');ok(d.version==='2.0.0','draft version');ok(d.ppq===960,'PPQ');
 ok(d.song && typeof d.song==='object','song');
 const t=d.timeline;ok(t && typeof t==='object','timeline');
 const sections=arr(t.sections,'sections');unique(sections.map(x=>x.id),'section');
 for(const s of sections){nat(s.start,'section start');pos(s.duration,'section duration');ok(typeof s.name==='string','section name')}
 for(const m of arr(t.meterChanges,'meters')){nat(m.at,'meter at');pos(m.numerator,'numerator');ok([1,2,4,8,16,32,64].includes(m.denominator),'denominator')}
 for(const q of arr(t.tempoChanges,'tempos')){nat(q.at,'tempo at');ok(typeof q.bpm==='number'&&q.bpm>0,'bpm')}
 const chords=arr(d.harmony,'harmony');unique(chords.map(x=>x.id),'chord');
 for(const c of chords){nat(c.start,'chord start');pos(c.duration,'chord duration');ok(typeof c.symbol==='string','chord symbol');if(c.noteProfile!==undefined){arr(c.noteProfile,'noteProfile');for(const pitch of c.noteProfile){ok(Number.isInteger(pitch)&&pitch>=0&&pitch<=127,'noteProfile pitch range')}}}
 for(const c of chords){ok(!(c.symbol==='N.C.' && c.noteProfile!==undefined && c.noteProfile.length>0),'N.C. must not contain noteProfile pitches')}
 const tracks=arr(d.melodies,'melodies'),notes=[];unique(tracks.map(x=>x.id),'track');
 const globalClipIds=[];
 for(const tr of tracks){ok(['vocal-main','vocal-other','instrumental'].includes(tr.role),'track role'); const ns=arr(tr.notes,'notes');
  for(const n of ns){notes.push(n.id);nat(n.start,'note start');pos(n.duration,'note duration');ok(Number.isInteger(n.pitch)&&n.pitch>=0&&n.pitch<=127,'pitch')}
  const localNotes=new Map(ns.map(n=>[n.id,n]));const occupied=new Set();let previousClipEnd=-1;
  for(const clip of tr.clips||[]){id(clip.id,'clip id');globalClipIds.push(clip.id);nat(clip.start,'clip start');pos(clip.duration,'clip duration');arr(clip.noteIds,'clip noteIds');
   ok(clip.start>=previousClipEnd,'overlapping clips');previousClipEnd=clip.start+clip.duration;
   const seen=new Set();for(const nid of clip.noteIds){ok(!seen.has(nid),'repeated note within clip');seen.add(nid);ok(localNotes.has(nid),'clip cross-track reference');ok(!occupied.has(nid),'note in multiple clips');occupied.add(nid);const n=localNotes.get(nid);ok(n.start>=clip.start && n.start+n.duration<=clip.start+clip.duration,'note outside clip');}
  }
 }
 const noteIds=unique(notes,'note');unique(globalClipIds,'clip');
 for(const tr of tracks)for(const clip of tr.clips||[])for(const n of clip.noteIds)ok(noteIds.has(n),'clip note reference');
 const l=d.lyrics;ok(l && typeof l==='object','lyrics');
 const docs=arr(l.documents,'documents'),ph=arr(l.phrases,'phrases'),units=arr(l.units,'units'),links=arr(l.alignments,'alignments');
 const docIds=unique(docs.map(x=>x.id),'document');for(const x of docs)ok(typeof x.text==='string','document text');
 const phraseIds=unique(ph.map(x=>x.id),'phrase');for(const x of ph){ok(docIds.has(x.documentId),'phrase document reference');nat(x.startOffset,'phrase start offset');nat(x.endOffset,'phrase end offset');ok(x.endOffset>=x.startOffset,'phrase offsets')}
 const unitIds=unique(units.map(x=>x.id),'unit');for(const x of units){ok(phraseIds.has(x.phraseId),'unit phrase reference');nat(x.startOffset,'unit start offset');nat(x.endOffset,'unit end offset')}
 unique(links.map(x=>x.id),'alignment');for(const x of links){ok(unitIds.has(x.unitId),'alignment unit reference');for(const n of arr(x.noteIds,'alignment notes'))ok(noteIds.has(n),'alignment missing note: '+n)}
 const unitsById=new Map(units.map(u=>[u.id,u]));const vocalSeen=new Set(), assignedNotes=new Set();
 for(const v of l.vocalUnits||[]){
  id(v.id,'vocal unit id');ok(!vocalSeen.has(v.unitId),'duplicate vocal unit per canonical unit');vocalSeen.add(v.unitId);
  ok(unitsById.has(v.unitId),'missing canonical lyric unit');
  ok(typeof v.language==='string' && v.language.length<=128 && /^(?:[A-Za-z]{2,3}(?:-[A-Za-z]{4})?(?:-(?:[A-Za-z]{2}|[0-9]{3}))?(?:-[A-Za-z0-9]{5,8}|-[0-9][A-Za-z0-9]{3})*|und|mul)(?:-x(?:-[A-Za-z0-9]{1,8})+)?$/.test(v.language),'invalid language tag');
  ok(Array.isArray(v.syllables)&&v.syllables.length>0&&v.syllables.every(x=>typeof x==='string'&&x.length>0),'invalid vocal syllables');
  if(v.vocalText!==undefined)ok(typeof v.vocalText==='string'&&v.vocalText.length>0,'invalid vocalText');
  if(v.segmentation!==undefined)ok(['mora','syllable','phoneme','custom'].includes(v.segmentation),'invalid segmentation');
  if(v.textDirection!==undefined)ok(['ltr','rtl','auto'].includes(v.textDirection),'invalid text direction');
  if(v.phoneticAlphabet!==undefined)ok(['IPA','X-SAMPA','vendor','other'].includes(v.phoneticAlphabet),'invalid phonetic alphabet');
  if(v.language.toLowerCase().startsWith('en')&&v.vocalText!==undefined)ok(v.syllables.join('').toLowerCase()===v.vocalText.toLowerCase(),'English syllable reconstruction');
  const usedIndices=new Set();let prevStart=-1;
  for(const a of v.assignments||[]){ok(Number.isInteger(a.index)&&a.index>=0&&a.index<v.syllables.length&&!usedIndices.has(a.index),'invalid or repeated vocal syllable index');usedIndices.add(a.index);
   ok(Array.isArray(a.noteIds)&&a.noteIds.length>0&&new Set(a.noteIds).size===a.noteIds.length,'invalid vocal note IDs');
   let starts=[];for(const n of a.noteIds){ok(noteIds.has(n),'vocal assignment missing note');ok(!assignedNotes.has(n),'note assigned to multiple vocal units');assignedNotes.add(n);for(const tr of tracks){let found=tr.notes.find(x=>x.id===n);if(found)starts.push(found.start)}}
   ok(starts.every((x,i)=>i===0||x>=starts[i-1])&&starts[0]>=prevStart,'unordered vocal notes');prevStart=starts[starts.length-1];
  }
 }
 // RC candidate v0.115: IDs occupy a single document-wide namespace.
 const allObjectIds=[...sections.map(x=>x.id),...chords.map(x=>x.id),...tracks.map(x=>x.id),...notes,...globalClipIds,...docs.map(x=>x.id),...ph.map(x=>x.id),...units.map(x=>x.id),...links.map(x=>x.id),...(l.vocalUnits||[]).map(x=>x.id)];
 unique(allObjectIds,'global object');
 return true;
}
function main(){let pass=0;const root=path.resolve(__dirname,'../conformance'),manifest=JSON.parse(fs.readFileSync(path.join(root,'manifest.json'),'utf8'));
 for(const item of manifest.cases){let observed=true,reason='';try{validate(JSON.parse(fs.readFileSync(path.join(root,item.file),'utf8')))}catch(e){observed=false;reason=e.message}
  const good=observed===item.valid;if(good)pass++;console.log(`${good?'PASS':'FAIL'} ${item.file}: observed=${observed} expected=${item.valid}${reason?' ('+reason+')':''}`)}
 console.log(`Independent Node verdicts: ${pass}/${manifest.cases.length}`);if(pass!==manifest.cases.length)process.exitCode=1;
}
if(process.argv.includes('--verdict-json')){
 const root=path.resolve(__dirname,'../conformance');const manifest=JSON.parse(fs.readFileSync(path.join(root,'manifest.json'),'utf8'));
 const results=manifest.cases.map(c=>{try{validate(JSON.parse(fs.readFileSync(path.join(root,c.file),'utf8')));return {file:c.file,valid:true}}catch(e){return {file:c.file,valid:false,error:e.message}}});
 process.stdout.write(JSON.stringify({results})+'\n');
}else if(require.main===module)main();module.exports={validate};
