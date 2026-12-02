"""Run the skill's qr_consensus.build with extra MAP entries (skill dir is read-only)."""
import sys,json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W=sys.argv[1]; t=sys.argv[2]; mp=json.load(open(f'{W}/cons_map/{t}.json'))
qc.MAP[t]=(mp['rev'],[tuple(x) for x in mp['lines']])
if mp.get('cur'): qc.CUR[t]=mp['cur']
qc.CONS=f'{W}/cons/'; qc.SUPP=f'{W}/supplements/'
rows,miss=qc.build(t)
p=f'{W}/supplements/{t}.json'; sup=json.load(open(p))
sup['rows']=[r for r in sup['rows'] if not r.get('cons')]+rows
json.dump(sup,open(p,'w'),indent=1)
print(t,len(rows),'cons rows; missing:',miss)
