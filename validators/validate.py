#!/usr/bin/env python3
"""Validate OSTF 2.0.0 wire payloads without version rewriting."""
from pathlib import Path
import json,sys
from jsonschema import Draft202012Validator
from ostf_layers import validate_v04
ROOT=Path(__file__).resolve().parent.parent
SCHEMA=json.loads((ROOT/'schema/ostf-2.0.schema.json').read_text(encoding='utf-8'))
Draft202012Validator.check_schema(SCHEMA)
def check(path):
 d=json.loads(Path(path).read_text(encoding='utf-8'))
 structural=[e.message for e in Draft202012Validator(SCHEMA).iter_errors(d)]
 if structural:return structural
 return validate_v04(d)
if __name__=='__main__':
 ok=True
 for a in sys.argv[1:]:
  try:errs=check(a)
  except Exception as e:errs=[str(e)]
  print(('PASS ' if not errs else 'FAIL ')+str(a)+(' : '+'; '.join(errs) if errs else ''))
  ok=ok and not errs
 sys.exit(0 if ok and len(sys.argv)>1 else 1)
