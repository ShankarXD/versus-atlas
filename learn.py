"""Which kinds of reels do people finish, share and watch? Read fresh from Facebook and Instagram each time and used only to choose the next topic.
Nothing private is printed or stored: the numbers stay in memory."""
import json,math,datetime,collections,random,urllib.parse
KIND={'wb':'countries','ow':'countries','c2':'country battle','f2':'football','fr':'football','or':'olympics','oa':'olympics','a2':'animals','ar':'animals','p2':'money','pr':'money','ph':'money','bc':'money','wv':'fame battle','wr':'fame race','wt':'fame race','gc':'places','gw':'places','jb':'jobs','jv':'jobs','wl':'records','tp':'trending','iv':'money','bm':'countries','gr':'goat race','so':'stat shootout','st':'usa'}
def group(sp): return KIND.get(sp['k'],'other')+(' short' if sp.get('sh') else '')
def scores(run,plan,now):
    q=urllib.parse.quote(run.TOK);by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};S=collections.defaultdict(list);bad=0
    L=[r for r in run.state['posted'].values() if r.get('at') and r.get('topic') in by and datetime.timedelta(hours=30)<=now-datetime.datetime.fromisoformat(r['at'])<=datetime.timedelta(days=45)][-70:]
    for r in L:
        v=[]
        if r.get('instagram'):
            try:
                d={m['name']:m['values'][0]['value'] for m in run.call('GET',f"{run.API}/{r['instagram']}/insights?metric=views,reach,shares,saved,ig_reels_avg_watch_time&access_token={q}",t=30)['data']}
                reach=max(1,d.get('reach',0));v.append(math.log2(1+d.get('views',0))+2*math.log2(1+100*(d.get('shares',0)+d.get('saved',0))/reach)+min(3,d.get('ig_reels_avg_watch_time',0)/5000))
            except Exception: bad+=1
        if r.get('facebook'):
            try: v.append(math.log2(1+run.call('GET',f"{run.API}/{r['facebook']}?fields=views&access_token={q}",t=30)['views']))
            except Exception: bad+=1
        if v: S[group(by[r['topic']])].append(sum(v)/len(v))
        if bad>12 and not S: return {}
    n=sum(map(len,S.values()))
    if n<24: return {}
    mu=sum(map(sum,S.values()))/n;return {g:(sum(v)+4*mu)/(len(v)+4)-mu for g,v in S.items()}
def picks(run,plan,day,slot):
    """what could go out in this place: today's planned topic and the ones planned here for the coming weeks (football keeps its two places)"""
    W=run.state.setdefault('swap',{});done={r.get('topic') for r in run.state['posted'].values()};o=[];tp=0
    by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']}
    for d in range(day,min(len(plan['days']),day+(60 if slot==2 else 21))+1):
        q=plan['days'][d-1]
        if len(q)<slot: continue
        k=f'{d}-{slot}';x=by.get(W.get(k) or q[slot-1]['_'])
        if not x or x['_'] in done or x['_'] in [y['_'] for _,y in o]: continue
        if x['k']=='tp':   # the weekly look-ups go in their order
            tp+=1
            if tp>1: continue
        o.append((k,x))
    return o
def people(x): return set(x.get('p') or [x.get('a'),x.get('b')]) if x['k'] in('gr','so') else set()
def swap(run,plan,day,slot,now):
    """the best one waiting goes out: its viral score, what this page's viewers really watched, and some variety. The planned topic takes the other one's place, so nothing is lost or repeated"""
    import viral
    C=picks(run,plan,day,slot)
    if len(C)<2: return
    V=run.state.setdefault('viral',{})
    try: s=scores(run,plan,now)
    except Exception: s={}
    try: viral.rate([(x['_'],x['_'].title()) for _,x in C],V,'"Versus Atlas", 35-second animated comparison videos (rankings, battles, cartoon football races) on Facebook and Instagram')
    except Exception as e: print('no viral scores:',repr(e)[:80])
    by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};old=[by[r['topic']] for r in run.state['posted'].values() if r.get('topic') in by][-9:]
    same=[x for x in old if (x['k'] in('gr','so'))==(slot!=2)]
    def worth(z):
        x=z[1];v=viral.score(V,x['_'])+max(-15,min(15,8*s.get(group(x),0)))
        if slot==2: v-=sum(p for p,y in zip((14,7,4),reversed(same)) if KIND.get(y['k'])==KIND.get(x['k']))
        else: v-=sum(5*len(people(x)&people(y)) for y in same[-4:])
        return v
    k,x=max(C,key=worth);print(f"best of {len(C)}: {x['_']} (viral score {viral.score(V,x['_'])})",flush=True);key=f'{day}-{slot}'
    if k!=key: W=run.state['swap'];cur=W.get(key) or plan['days'][day-1][slot-1]['_'];W[key]=x['_'];W[k]=cur
