"""Validate package against the supported subset of schemas.
Validates: source.schema.json, record.schema.json, validation.schema.json.
The checker intentionally uses no third-party jsonschema dependency.
The subset is documented in schemas/README.md.
"""
import datetime,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]

VALIDATION_STATUS_ENUM={"passed","partial","failed","not-run"}
EVIDENCE_LEVEL_ENUM={"Official-current","Official-versioned","Observed-working","Observed-export","Example-only","Inferred","Unverified"}
RECORD_STATUS_ENUM={"verified-source","verified-runtime","unverified","gap"}

def check():
 errors=[]
 def load(path):
  try:return json.loads(path.read_text(encoding='utf-8-sig'))
  except (OSError,json.JSONDecodeError) as exc:errors.append(f'{path.relative_to(ROOT)}: cannot load JSON: {exc}');return None
 def obj(value):return isinstance(value,dict)
 def nonempty(value):return isinstance(value,str) and bool(value.strip())
 def date(value):
  try:datetime.date.fromisoformat(value);return True
  except (TypeError,ValueError):return False

 src_schema=load(ROOT/'schemas'/'source.schema.json')
 rec_schema=load(ROOT/'schemas'/'record.schema.json')
 val_schema=load(ROOT/'schemas'/'validation.schema.json')
 ts_schema=load(ROOT/'schemas'/'troubleshooting.schema.json')
 source_doc=load(ROOT/'references'/'sources.json')
 catalog=load(ROOT/'catalogs'/'records.json')
 troubleshooting_doc=load(ROOT/'references'/'troubleshooting.json')
 fixtures_doc=load(ROOT/'references'/'fixtures.json')
 aliases_doc=load(ROOT/'references'/'symbol_aliases.json')
 objidx_doc=load(ROOT/'references'/'object_index.json')
 manifest=load(ROOT/'manifest.json')
 if not all(obj(x) for x in (src_schema,rec_schema,val_schema,ts_schema,source_doc,catalog,troubleshooting_doc,fixtures_doc,aliases_doc,objidx_doc,manifest)):
  return errors,0,0

 # Ensure schemas themselves are readable and carry the supported contract markers.
 for path,schema in (('source.schema.json',src_schema),('record.schema.json',rec_schema),('validation.schema.json',val_schema),('troubleshooting.schema.json',ts_schema)):
  if schema.get('type')!='object' or not isinstance(schema.get('required'),list) or not isinstance(schema.get('properties'),dict):
   errors.append(f'{path}: unsupported schema contract')

 if not nonempty(source_doc.get('schema_version')) or not date(source_doc.get('accessed')):
  errors.append('sources.json: schema_version/accessed invalid')

 sources=source_doc.get('sources');records=catalog.get('records')
 if not isinstance(sources,list):errors.append('sources.json: sources must be array');sources=[]
 if not isinstance(records,list):errors.append('records.json: records must be array');records=[]

 allowed_source=set(src_schema.get('properties',{}))
 required_source=set(src_schema.get('required',[]))
 props=src_schema.get('properties',{}).get('sources',{}).get('items',{}).get('properties',{})
 req_source_item=set(src_schema.get('properties',{}).get('sources',{}).get('items',{}).get('required',[]))
 ids=set()
 for i,s in enumerate(sources):
  label=f'sources[{i}]'
  if not obj(s):errors.append(f'{label} must be object');continue
  extra=set(s)-set(props)
  if extra:errors.append(f'{label} additional properties forbidden: {sorted(extra)}')
  for k in req_source_item:
   if k not in s:errors.append(f'{label} missing {k}')
  for k,v in s.items():
   spec=props.get(k,{})
   if spec.get('type')=='string' and not isinstance(v,str):errors.append(f'{label}.{k} must be string')
   if spec.get('type')=='string' and isinstance(v,str) and spec.get('minLength',0)>0 and len(v)<spec['minLength']:errors.append(f'{label}.{k} too short')
   if 'enum' in spec and v not in spec['enum']:errors.append(f'{label}.{k} outside enum')
   if k=='topics' and (not isinstance(v,list) or not all(nonempty(x) for x in v)):errors.append(f'{label}.topics must be nonempty string array')
   if k=='accessed' and not date(v):errors.append(f'{label}.accessed invalid date')
   if k=='url' and (not isinstance(v,str) or not re.match(r'^https?://[^\s]+$',v)):errors.append(f'{label}.url invalid URI')
   if k=='id' and isinstance(v,str) and not re.fullmatch(spec.get('pattern','.*'),v):errors.append(f'{label}.id violates pattern')
  sid=s.get('id')
  if sid in ids:errors.append(f'duplicate source id {sid}')
  ids.add(sid)

 for field in set(source_doc)-allowed_source:
  errors.append(f'sources.json additional property forbidden: {field}')
 for field in required_source:
  if field not in source_doc:errors.append(f'sources.json missing {field}')

 # Validate each record against schema-described required/properties/enum/types and source integrity.
 record_props=rec_schema.get('properties',{})
 required=set(rec_schema.get('required',[]))
 seen=set()
 validation_files_to_check=[]
 for i,r in enumerate(records):
  label=f'records[{i}]'
  if not obj(r):errors.append(f'{label} must be object');continue
  extra=set(r)-set(record_props)
  if extra:errors.append(f'{label} additional properties forbidden: {sorted(extra)}')
  for k in required-set(r):errors.append(f'{label} missing {k}')
  for k,v in r.items():
   spec=record_props.get(k,{})
   typ=spec.get('type')
   ok=(typ is None or (typ=='string' and isinstance(v,str)) or (typ=='array' and isinstance(v,list)) or (isinstance(typ,list) and any((t=='null' and v is None) or (t=='string' and isinstance(v,str)) or (t=='object' and isinstance(v,dict)) for t in typ)))
   if not ok:errors.append(f'{label}.{k} wrong type')
   if typ=='string' and isinstance(v,str) and spec.get('minLength',0)>0 and len(v)<spec['minLength']:errors.append(f'{label}.{k} too short')
   if typ=='array' and isinstance(v,list) and len(v)<spec.get('minItems',0):errors.append(f'{label}.{k} too few items')
   if 'enum' in spec and v not in spec['enum']:errors.append(f'{label}.{k} outside enum')
   if k=='id' and isinstance(v,str) and not re.fullmatch(spec.get('pattern','.*'),v):errors.append(f'{label}.id violates pattern')
  # Enforce record status enum
  rstatus=r.get('status')
  if rstatus is not None and rstatus not in RECORD_STATUS_ENUM:
   errors.append(f'{label}.status {rstatus!r} outside enum {sorted(RECORD_STATUS_ENUM)}')
  rid=r.get('id')
  if rid in seen:errors.append(f'duplicate record id {rid}')
  seen.add(rid)
  refs=r.get('source_ids',[])
  if isinstance(refs,list):
   for sid in refs:
    if sid not in ids:errors.append(f'{label} references unknown source {sid}')
  # Observed-working requires validation_run
  if r.get('evidence') == 'Observed-working':
   validation_run = r.get('validation_run')
   if not nonempty(validation_run):
    errors.append(f'{label} Observed-working requires validation_run')
   else:
    record_path = (ROOT / validation_run).resolve()
    if not record_path.is_relative_to(ROOT) or not record_path.is_file():
     errors.append(f'{label} validation_run must refer to an existing package file')
    else:
     validation_files_to_check.append((label,record_path))
  # verified-runtime requires Observed-working evidence + validation_run
  if r.get('status') == 'verified-runtime':
   if r.get('evidence') != 'Observed-working':
    errors.append(f'{label} verified-runtime requires evidence=Observed-working')
   if not nonempty(r.get('validation_run')):
    errors.append(f'{label} verified-runtime requires validation_run')

 # Validate each referenced validation.json against validation.schema.json subset.
 for label,vpath in validation_files_to_check:
  vdoc=load(vpath)
  if vdoc is None:continue
  vlabel=f'{label} -> {vpath.relative_to(ROOT)}'
  if not obj(vdoc):errors.append(f'{vlabel}: must be object');continue
  # Required fields
  for req in ('schema_version','status','evidence_level','review_date'):
   if req not in vdoc:errors.append(f'{vlabel}: missing required field {req}')
  # schema_version const
  if vdoc.get('schema_version')!='1.1.0':
   errors.append(f'{vlabel}: schema_version must be "1.1.0", got {vdoc.get("schema_version")!r}')
  # review_date must be a valid ISO date
  if 'review_date' in vdoc and not date(vdoc['review_date']):
   errors.append(f'{vlabel}: review_date {vdoc["review_date"]!r} is not a valid ISO date')
  # status enum
  vstatus=vdoc.get('status')
  if vstatus is not None and vstatus not in VALIDATION_STATUS_ENUM:
   errors.append(f'{vlabel}: status {vstatus!r} outside enum {sorted(VALIDATION_STATUS_ENUM)}')
  # evidence_level enum
  vevidence=vdoc.get('evidence_level')
  if vevidence is not None and vevidence not in EVIDENCE_LEVEL_ENUM:
   errors.append(f'{vlabel}: evidence_level {vevidence!r} outside enum')
  # partial/failed require status_reason
  if vstatus in ('partial','failed') and not nonempty(vdoc.get('status_reason')):
   errors.append(f'{vlabel}: status={vstatus!r} requires non-empty status_reason')
  # Observed-working requires environment
  if vevidence=='Observed-working' and not obj(vdoc.get('environment')):
   errors.append(f'{vlabel}: evidence_level=Observed-working requires environment object')
  # artifacts: in_repo:true files must exist
  artifacts=vdoc.get('artifacts')
  if obj(artifacts):
   for aname,adetail in artifacts.items():
    if not obj(adetail):continue
    if adetail.get('in_repo') is True:
     apath=(vpath.parent/aname).resolve()
     if not apath.is_file():
      errors.append(f'{vlabel}: artifact {aname!r} marked in_repo:true but file not found at {apath}')
    if adetail.get('in_repo') is False and not nonempty(adetail.get('waiver_reason')):
     errors.append(f'{vlabel}: artifact {aname!r} marked in_repo:false requires waiver_reason')

 # Validate troubleshooting.json entries
 ts_entries=troubleshooting_doc.get('troubleshooting',[])
 if not isinstance(ts_entries,list):
  errors.append('troubleshooting.json: troubleshooting must be array')
  ts_entries=[]
 ts_ids=set()
 for i,t in enumerate(ts_entries):
  tlabel=f'troubleshooting[{i}]'
  if not obj(t):errors.append(f'{tlabel} must be object');continue
  for req in ('id','title','symptom','cause','safe_fix','evidence','source_ids'):
   if req not in t:errors.append(f'{tlabel} missing {req}')
  tid=t.get('id')
  if tid in ts_ids:errors.append(f'duplicate troubleshooting id {tid}')
  ts_ids.add(tid)
  if t.get('evidence') and t['evidence'] not in EVIDENCE_LEVEL_ENUM:
   errors.append(f'{tlabel}.evidence {t["evidence"]!r} outside enum')
  for sid in t.get('source_ids',[]):
   if sid not in ids:errors.append(f'{tlabel} references unknown source {sid}')

 # Validate symbol_aliases.json referential integrity (AR2-04)
 record_ids_set={r.get('id') for r in records if obj(r)}
 if obj(aliases_doc):
  aliases=aliases_doc.get('aliases',[])
  if not isinstance(aliases,list):
   errors.append('symbol_aliases.json: aliases must be array')
   aliases=[]
  for i,a in enumerate(aliases):
   alabel=f'symbol_aliases[{i}]'
   if not obj(a):errors.append(f'{alabel} must be object');continue
   for req in ('alias','canonical','context','record_ids','source_ids'):
    if req not in a:errors.append(f'{alabel} missing {req}')
   for rid in a.get('record_ids',[]):
    if rid not in record_ids_set:
     errors.append(f'{alabel} references unknown record {rid}')
   for sid in a.get('source_ids',[]):
    if sid not in ids:
     errors.append(f'{alabel} references unknown source {sid}')

 # Validate object_index.json referential integrity (AR2-04)
 fixture_ids_set=set()
 if obj(fixtures_doc):
  fixture_ids_set={f.get('fixture_id') for f in fixtures_doc.get('fixtures',[]) if obj(f)}
 if obj(objidx_doc):
  objects=objidx_doc.get('objects',[])
  if not isinstance(objects,list):
   errors.append('object_index.json: objects must be array')
   objects=[]
  for i,o in enumerate(objects):
   olabel=f'object_index[{i}]'
   if not obj(o):errors.append(f'{olabel} must be object');continue
   for req in ('tool','record_ids','example_ids','source_ids'):
    if req not in o:errors.append(f'{olabel} missing {req}')
   for rid in o.get('record_ids',[]):
    if rid not in record_ids_set:
     errors.append(f'{olabel} references unknown record {rid}')
   for rid in o.get('example_ids',[]):
    if rid not in record_ids_set:
     errors.append(f'{olabel} references unknown example record {rid}')
   for sid in o.get('source_ids',[]):
    if sid not in ids:
     errors.append(f'{olabel} references unknown source {sid}')
   fid=o.get('fixture_id')
   if fid and fid not in fixture_ids_set:
    errors.append(f'{olabel} references unknown fixture {fid}')
   for tid in o.get('troubleshooting_ids',[]):
    if tid not in ts_ids:
     errors.append(f'{olabel} references unknown troubleshooting entry {tid}')

 if not isinstance(manifest.get('targets'),dict) or not manifest['targets']:
  errors.append('manifest.targets must be non-empty object')
 return errors,len(ids),len(records)

def main():
 errors,source_count,record_count=check()
 if errors:print('\n'.join(errors));return 1
 print(f'Package check passed: {source_count} sources, {record_count} records. Schema constraints enforced including validation.json vocabulary; runtime compatibility not inferred.');return 0
if __name__=='__main__':sys.exit(main())
