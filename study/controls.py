"""Development fixtures and rejection of malformed declared credits."""
import copy,json
from pathlib import Path
from run import pack,decode,validate,canonical,compressed
empty={'actors':[],'records':[]};actor={'id':'p','label':'Fictional contributor'};one={'actors':[actor],'records':[{'id':'v','work':'w','language':'en','title':'Fixture','credits':[{'person':'p','role':'curator'}]}]};two=copy.deepcopy(one);two['records'].append({'id':'v-ht','work':'w','language':'ht','title':'Fixture','credits':[{'person':'p','role':'translator'}]})
for source in [empty,one,two]:
 for kind in ['nested','reference']:assert decode(pack(source,kind))==source
bad=[]
for name in ['duplicate_person','empty_person','empty_label','duplicate_version','unknown_person','invalid_role','duplicate_credit','empty_language']:
 c=copy.deepcopy(one)
 if name=='duplicate_person':c['actors'].append(c['actors'][0])
 elif name=='empty_person':c['actors'][0]['id']=''
 elif name=='empty_label':c['actors'][0]['label']=''
 elif name=='duplicate_version':c['records'].append(c['records'][0])
 elif name=='unknown_person':c['records'][0]['credits'][0]['person']='unknown'
 elif name=='invalid_role':c['records'][0]['credits'][0]['role']='unknown'
 elif name=='duplicate_credit':c['records'][0]['credits'].append(c['records'][0]['credits'][0])
 else:c['records'][0]['language']=''
 try:validate(c)
 except ValueError:bad.append(name)
 else:raise AssertionError('Invalid source accepted: '+name)
Path('analysis').mkdir(exist_ok=True)
report={'analytic_lossless_roundtrips':6,'invalid_sources_rejected':bad};Path('analysis/controls.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
