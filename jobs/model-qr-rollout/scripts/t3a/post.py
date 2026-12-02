import json
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3a'
p=f'{W}/docs/Chroma.json'; d=json.load(open(p)); d['id']=d['ticker']='Chroma'; json.dump(d,open(p,'w'))
p=f'{W}/docs/FIG.json'; d=json.load(open(p)); d['title']='Figma Inc. Quarterly Review $mm'; json.dump(d,open(p,'w'))
print('post ok')
