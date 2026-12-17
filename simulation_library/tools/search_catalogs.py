import argparse,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
TOOL_SOURCES={'matlab':{'matlab-docs'},'simulink':{'simulink-docs'},'simscape-electrical':{'simscape-electrical-docs','simscape-migration'},'dpsim':{'dpsim-docs','dpsim-source'},'paraemt':{'paraemt-source'},'pyspice':{'pyspice-docs','pyspice-source'},'meep':{'meep-docs'},'openems':{'openems-docs'},'mufem':{'mufem-docs','mufem-source'}}
def load(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
def main():
 p=argparse.ArgumentParser(description='Search records and sources; filters apply to both result sets')
 p.add_argument('query',nargs='?');p.add_argument('--tool');p.add_argument('--version');p.add_argument('--type',dest='record_type');p.add_argument('--evidence');p.add_argument('--sources',action='store_true',help='include all sources matching filters when no query is given')
 a=p.parse_args()
 try:
  sources=load('references/sources.json')['sources'];records=load('catalogs/records.json')['records']
  tool=a.tool.lower() if a.tool else None
  if tool and tool not in TOOL_SOURCES: p.error(f'unknown tool: {a.tool}')
  def search_match(blob):return all(term in blob for term in (a.query or '').lower().split())
  def source_match(s):
   if tool and s.get('id') not in TOOL_SOURCES[tool]:return False
   if a.version and a.version.casefold() not in s.get('version_scope','').casefold():return False
   if a.evidence and a.evidence != s.get('evidence'):return False
   if a.record_type and a.record_type not in s.get('topics',[]):return False
   return search_match(json.dumps(s,ensure_ascii=False).casefold())
  def record_match(r):
   if tool and r.get('tool','').casefold()!=tool:return False
   if a.version and a.version.casefold() not in r.get('version_scope','').casefold():return False
   if a.evidence and r.get('evidence')!=a.evidence:return False
   if a.record_type and r.get('record_type')!=a.record_type:return False
   return search_match(json.dumps(r,ensure_ascii=False).casefold())
  matched_records=[r for r in records if record_match(r)]
  source_map={s['id']:s for s in sources}; allowed={s['id'] for s in sources if source_match(s)}
  cited={sid for r in matched_records for sid in r.get('source_ids',[]) if sid in source_map and sid in allowed}
  # Records requiring citations are excluded if their citations do not satisfy active source filters.
  records_out=[r for r in matched_records if not r.get('source_ids') or any(sid in cited for sid in r.get('source_ids',[]))]
  sources_out=[s for s in sources if s['id'] in cited]
  if a.sources or a.query or any((tool,a.version,a.record_type,a.evidence)):
   direct=[s for s in sources if source_match(s)]
   known={s['id'] for s in sources_out};sources_out += [s for s in direct if s['id'] not in known]
  result={'records':records_out,'sources':sources_out};print(json.dumps(result,indent=2,ensure_ascii=False));return 0 if records_out or sources_out else 1
 except (OSError,KeyError,TypeError,json.JSONDecodeError) as e:
  print(f'catalog search failed: {e}',file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
