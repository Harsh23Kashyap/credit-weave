"""Measure authored credit-format roundtrips and exact packet bytes."""
import argparse,gzip,hashlib,io,json,platform,time,zlib
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FORMATS=['nested','flat','reference']
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def compressed(data):
 buffer=io.BytesIO()
 with gzip.GzipFile(filename='',mode='wb',fileobj=buffer,compresslevel=9,mtime=0) as f:f.write(data)
 b=bytearray(buffer.getvalue());b[9]=255;return bytes(b)
def validate(case):
 actors=case['actors'];records=case['records'];ids=[a['id'] for a in actors]
 if len(set(ids))!=len(ids) or any(not isinstance(a['id'],str) or not a['id'] or not isinstance(a['label'],str) or not a['label'] for a in actors):raise ValueError('Invalid contributor catalog')
 versions=[r['id'] for r in records]
 if len(set(versions))!=len(versions):raise ValueError('Duplicate version ID')
 for r in records:
  if any(not isinstance(r[k],str) or not r[k] for k in ['id','work','language','title']):raise ValueError('Invalid version metadata')
  pairs=[(c['person'],c['role']) for c in r['credits']]
  if len(pairs)!=len(set(pairs)) or any(person not in ids or role not in ['curator','consultant','translator'] for person,role in pairs):raise ValueError('Invalid role credit')
 return True

def pack(case,method):
 validate(case);actors=case['actors'];lookup={a['id']:a for a in actors};versions=[];links=[]
 for record in case['records']:
  v={k:value for k,value in record.items() if k!='credits'}
  if method=='nested':v['credits']=[{'person':lookup[c['person']],'role':c['role']} for c in record['credits']]
  else:
   for c in record['credits']:links.append([record['id'],c['person'],c['role']])
  versions.append(v)
 result={'schema':method+'-v1','actors':actors,'versions':versions}
 if method=='reference':result['credits']=links
 elif method=='flat':result['credits']=[list(pair) for pair in sorted({(p,r) for v,p,r in links})]
 return result

def decode(packet):
 kind=packet['schema'];out=[]
 for v in packet['versions']:
  row={k:x for k,x in v.items() if k!='credits'}
  if kind=='nested-v1':credits=[{'person':c['person']['id'],'role':c['role']} for c in v['credits']]
  elif kind=='reference-v1':credits=[{'person':p,'role':r} for version,p,r in packet['credits'] if version==v['id']]
  elif kind=='flat-v1':credits=[{'person':p,'role':r} for p,r in packet['credits']]
  else:raise ValueError('Unknown format')
  row['credits']=credits;out.append(row)
 return {'actors':packet['actors'],'records':out}
def edges(records):return {(v['id'],c['person'],c['role']) for v in records for c in v['credits']}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args();out=Path(args.output);out.mkdir(parents=True,exist_ok=True);start=time.monotonic()
 for name,digest in json.loads((ROOT/'SCIENTIFIC_SEAL.json').read_text()).items():assert sha((ROOT/name).read_bytes())==digest
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text());results=[]
 for case in cohort:
  assert time.monotonic()-start<300,'Frozen 300-second budget exceeded'
  folder=out/f"case-{case['id']:03}";folder.mkdir(exist_ok=True);record={k:case[k] for k in ['id','objects','people','translation_coverage','presentation_order']};record['version_count']=len(case['records']);record['source_credit_edges']=len(edges(case['records']));record['formats']={};truth=edges(case['records'])
  for kind in FORMATS:
   packet=pack(case,kind);raw=canonical(packet);gz=compressed(raw);(folder/(kind+'.json')).write_bytes(raw);(folder/(kind+'.json.gz')).write_bytes(gz);decoded=decode(packet);actual=edges(decoded['records']);false=actual-truth;missing=truth-actual
   if kind!='flat':assert decoded=={'actors':case['actors'],'records':case['records']}
   record['formats'][kind]={'raw_bytes':len(raw),'gzip_bytes':len(gz),'json_sha256':sha(raw),'gzip_sha256':sha(gz),'false_edges':[list(x) for x in sorted(false)],'missing_edges':[list(x) for x in sorted(missing)],'lossless':decoded=={'actors':case['actors'],'records':case['records']}}
  record['gzip_delta']=record['formats']['reference']['gzip_bytes']-record['formats']['nested']['gzip_bytes'];record['raw_delta']=record['formats']['reference']['raw_bytes']-record['formats']['nested']['raw_bytes'];(folder/'audit.json').write_bytes(canonical(record)+b'\n');results.append(record)
 def stats(field):
  values=[r[field] for r in results];mean=Fraction(sum(values),len(values));return {'better':sum(x<0 for x in values),'tied':sum(x==0 for x in values),'worse':sum(x>0 for x in values),'mean_delta':[mean.numerator,mean.denominator],'minimum_delta':min(values),'maximum_delta':max(values)}
 summary={'contexts':len(results),'gzip_reference_minus_nested':stats('gzip_delta'),'raw_reference_minus_nested':stats('raw_delta'),'flat_false_edges':sum(len(r['formats']['flat']['false_edges']) for r in results),'flat_missing_edges':sum(len(r['formats']['flat']['missing_edges']) for r in results),'flat_lossless_contexts':sum(r['formats']['flat']['lossless'] for r in results),'nested_lossless_contexts':sum(r['formats']['nested']['lossless'] for r in results),'reference_lossless_contexts':sum(r['formats']['reference']['lossless'] for r in results)}
 (out/'summary.json').write_bytes(canonical(summary)+b'\n');(out.parent/(out.name+'-runtime.json')).write_text(json.dumps({'seconds':time.monotonic()-start,'python':platform.python_version(),'platform':platform.platform(),'zlib_build':zlib.ZLIB_VERSION,'zlib_runtime':zlib.ZLIB_RUNTIME_VERSION},indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
