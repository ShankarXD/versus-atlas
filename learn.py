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
def swap(run,plan,day,slot,now):
    """twice a day the planned topic changes places with the next one of the kind that does best, so nothing is lost or repeated"""
    W=run.state.setdefault('swap',{});key=f'{day}-{slot}'
    if slot not in(3,5) or key in W: return
    try: s=scores(run,plan,now)
    except Exception: s={}
    if len(s)<3: return
    best=sorted((g for g in s if g not in('goat race','stat shootout','trending')),key=lambda g:-s[g]);
    if len(best)<2: return
    r=random.Random(day*10+slot);want=best[0] if r.random()<.65 else best[1]
    if s[want]<=0: return
    cur=W.get(key) or plan['days'][day-1][slot-1]['_']
    for d in range(day+1,min(len(plan['days']),day+90)):
        for i,x in enumerate(plan['days'][d-1],1):
            k=f'{d}-{i}'
            if group(x)==want and k not in W: W[key]=x['_'];W[k]=cur;print('learned from earlier reels: moved a topic forward');return
