"""Independently inspect declared credits, decoded packets and stored byte metrics."""
import argparse,copy,gzip,hashlib,json,struct,time,zlib
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def inspect(source,packets,audit,raws,gzips):
 expected={r['id']:{(c['person'],c['role']) for c in r['credits']} for r in source['records']};actors={a['id']:a['label'] for a in source['actors']};reference={r['id']:{k:v for k,v in r.items() if k!='credits'} for r in source['records']}
 for kind,packet in packets.items():
  assert packet['schema']==kind+'-v1';assert packet['actors']==source['actors'];assert [v['id'] for v in packet['versions']]==[v['id'] for v in source['records']]
  pairs={v:set() for v in reference};lists={v:[] for v in reference}
  for v in packet['versions']:
   assert {k:x for k,x in v.items() if k!='credits'}==reference[v['id']]
   if kind=='nested':
    for c in v['credits']:
     person=c['person'];assert actors[person['id']]==person['label'];pairs[v['id']].add((person['id'],c['role']));lists[v['id']].append((person['id'],c['role']))
  if kind=='reference':
   for vid,pid,role in packet['credits']:
    assert vid in pairs and pid in actors;pairs[vid].add((pid,role));lists[vid].append((pid,role))
  elif kind=='flat':
   assert packet['credits']==[list(x) for x in sorted({pair for x in expected.values() for pair in x})]
   for vid in pairs:
    for pid,role in packet['credits']:assert pid in actors;pairs[vid].add((pid,role));lists[vid].append((pid,role))
  if kind!='flat':
   assert pairs==expected
   for v in source['records']:assert lists[v['id']]==[(c['person'],c['role']) for c in v['credits']]
  actual={(vid,pid,role) for vid,ps in pairs.items() for pid,role in ps};truth={(vid,pid,role) for vid,ps in expected.items() for pid,role in ps};metrics=audit['formats'][kind]
  assert metrics['false_edges']==[list(x) for x in sorted(actual-truth)];assert metrics['missing_edges']==[list(x) for x in sorted(truth-actual)]
  exact=pairs==expected and all(lists[v['id']]==[(c['person'],c['role']) for c in v['credits']] for v in source['records'])
  assert metrics['lossless']==exact
  raw=raws[kind];gz=gzips[kind];assert json.loads(raw)==packet;assert raw==json.dumps(packet,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
  assert gzip.decompress(gz)==raw;assert gz[:3]==b'\x1f\x8b\x08' and gz[3]==0 and gz[4:8]==b'\0'*4 and gz[9]==255
  assert struct.unpack('<II',gz[-8:])==(zlib.crc32(raw)&0xffffffff,len(raw)&0xffffffff)
  assert metrics['raw_bytes']==len(raw) and metrics['gzip_bytes']==len(gz)
  assert metrics['json_sha256']==hashlib.sha256(raw).hexdigest() and metrics['gzip_sha256']==hashlib.sha256(gz).hexdigest()
 assert audit['gzip_delta']==len(gzips['reference'])-len(gzips['nested']);assert audit['raw_delta']==len(raws['reference'])-len(raws['nested']);assert audit['source_credit_edges']==sum(map(len,expected.values()))
 return True

def main():
 ap=argparse.ArgumentParser();ap.add_argument('directory');args=ap.parse_args();out=Path(args.directory);start=time.monotonic();cases=json.loads((ROOT/'inputs/cohort.json').read_text());audits=[]
 for source in cases:
  folder=out/f"case-{source['id']:03}";audit=json.loads((folder/'audit.json').read_text());assert audit['id']==source['id'];assert audit['version_count']==len(source['records'])
  raws={k:(folder/(k+'.json')).read_bytes() for k in ['nested','flat','reference']};gzips={k:(folder/(k+'.json.gz')).read_bytes() for k in raws};packets={k:json.loads(b) for k,b in raws.items()};inspect(source,packets,audit,raws,gzips);audits.append(audit)
 summary=json.loads((out/'summary.json').read_text());assert summary['contexts']==len(cases)==192
 for field,key in [('gzip_delta','gzip_reference_minus_nested'),('raw_delta','raw_reference_minus_nested')]:
  values=[r[field] for r in audits];mean=Fraction(sum(values),len(values));assert summary[key]=={'better':sum(x<0 for x in values),'tied':sum(x==0 for x in values),'worse':sum(x>0 for x in values),'mean_delta':[mean.numerator,mean.denominator],'minimum_delta':min(values),'maximum_delta':max(values)}
 for k in ['flat','nested','reference']:assert summary[k+'_lossless_contexts']==sum(r['formats'][k]['lossless'] for r in audits)
 for name in ['false','missing']:assert summary['flat_'+name+'_edges']==sum(len(r['formats']['flat'][name+'_edges']) for r in audits)
 mutations=[]
 for mutation in ['person_label','unknown_person','wrong_role','missing_credit','wrong_language','duplicate_credit','raw_size','gzip_corruption']:
  ps=copy.deepcopy(packets);a=copy.deepcopy(audit);gs=gzips.copy()
  if mutation=='person_label':ps['nested']['versions'][0]['credits'][0]['person']['label']='Incorrect label'
  elif mutation=='unknown_person':ps['reference']['credits'][0][1]='unknown'
  elif mutation=='wrong_role':ps['reference']['credits'][0][2]='invented-role'
  elif mutation=='missing_credit':ps['reference']['credits'].pop()
  elif mutation=='wrong_language':ps['reference']['versions'][0]['language']='xx'
  elif mutation=='duplicate_credit':ps['reference']['credits'].append(ps['reference']['credits'][0])
  elif mutation=='raw_size':a['formats']['reference']['raw_bytes']+=1
  else:gs['reference']=gzips['reference'][:-9]+bytes([gzips['reference'][-9]^1])+gzips['reference'][-8:]
  try:inspect(source,ps,a,raws,gs)
  except (AssertionError,KeyError,ValueError,OSError,EOFError,zlib.error):mutations.append(mutation)
  else:raise AssertionError('Mutation survived: '+mutation)
 report={'cases':192,'packets_checked':576,'gzip_payloads_headers_crc_checked':576,'summary_recomputed':True,'mutations_rejected':mutations,'seconds':time.monotonic()-start,'scope':'Independent packet interpretation and byte/edge arithmetic; Python gzip/zlib is shared compression infrastructure, not an independent compressor.'};(out.parent/(out.name+'-independent.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
