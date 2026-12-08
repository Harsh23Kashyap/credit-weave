"""Package saved fictional collections without source artwork or private acquisitions."""
import json,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;S=P/'site';(S/'data/cases').mkdir(parents=True,exist_ok=True);(S/'data/packets').mkdir(exist_ok=True)
cohort=json.loads((P/'inputs/cohort.json').read_text());index=[]
for case in cohort:
 folder=P/'results/original'/f"case-{case['id']:03}";audit=json.loads((folder/'audit.json').read_text());record={'source':case,'audit':audit}
 (S/'data/cases'/f"{case['id']:03}.json").write_text(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
 for kind in ['nested','flat','reference']:
  for ext in ['.json','.json.gz']:shutil.copy2(folder/(kind+ext),S/'data/packets'/f"{case['id']:03}-{kind}{ext}")
 index.append({k:v for k,v in audit.items() if k!='formats'})
(S/'data/index.json').write_text(json.dumps({'cases':index,'summary':json.loads((P/'results/original/summary.json').read_text()),'source':'https://dhq-static.digitalhumanities.org/pdf/000833.pdf','seal_commit':'71475d85790ea3925057c5be506a6524e55b65e1'},sort_keys=True,separators=(',',':'))+'\n')
for name in ['PROTOCOL.md','SCIENTIFIC_SEAL.json','READING.md','FINDINGS.md','DEVIATIONS.md','ENVIRONMENT.md']:
 if (P/name).exists():shutil.copy2(P/name,S/name)
shutil.copy2(P/'results/original-independent.json',S/'data/independent.json')
print('Packaged192fictionalcollections and576nativeJSON/gzippairs')
