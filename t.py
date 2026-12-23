import topics as T,time
for g,c in (('city','US'),('city','JP'),('stadium','GB'),('university','IN'),('bridge','CN'),('mountain','US'),('skyscraper','AE'),('river','BR'),('island','GR'),('lake','CA'),('waterfall','NO'),('volcano','ID'),('dam','CN'),('city','NP')):
    t=time.time()
    try: r=T.build(dict(k='gw',g=g,c=c,s=5));print(g,c,round(time.time()-t,1),r and [(x['n'],x['v'][-1]) for x in r['items'][:5]])
    except Exception as e: print(g,c,round(time.time()-t,1),str(e)[:90])
