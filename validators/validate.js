#!/usr/bin/env node
// OSTF 2.0.0 native semantic validation; structural schema checked separately.
const fs=require('node:fs');
const {validate}=require('./independent_reader.js');
let ok=true;
for(const file of process.argv.slice(2)){
 try{validate(JSON.parse(fs.readFileSync(file,'utf8'))); console.log('PASS '+file)}
 catch(e){ok=false;console.log('FAIL '+file+' : '+e.message)}
}
if(process.argv.length<3 || !ok)process.exitCode=1;
