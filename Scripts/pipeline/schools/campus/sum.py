import json,os,sys
for p in sys.argv[1:]:
    d=json.load(open(f'D:/PWWork/results/schools/{os.environ.get('PW_SCHOOL','lalkuthi')}/walk/{p}/walk.json'))
    o=[x for x in d['orders'] if x['fps']>0 and x['seconds']>.5] if 'orders' in d else [x for k in d.values() if isinstance(k,list) for x in k if isinstance(x,dict) and x.get('fps')]
    w=sorted(o,key=lambda x:x['mean_ms'])[-4:]
    print(p,'done',d['done'],'of',d['planned'],'failed',d['failed'],'falls',d['falls'],'stuck',d['stuck'],'mean ms %.1f'%(sum(x['mean_ms'] for x in o)/max(1,len(o))),'slowest',[(x['name'],x['mean_ms'],x['card_ms'],x['render_ms'],x['game_ms']) for x in w],'slow frames',len(d['slow']))
    bad=[x for x in o if not x['ok']]; print('  bad',[(x['name'],x['note'][:80]) for k in d.values() if isinstance(k,list) for x in k if isinstance(x,dict) and not x.get('ok',True)][:12])
