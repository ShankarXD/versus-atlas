"""Which kinds of reels do people finish, share and watch? Read fresh from Facebook and Instagram each time and used only to choose the next topic.
Nothing private is printed or stored: the numbers stay in memory."""
import json,math,re,datetime,collections,random,urllib.parse
KIND={'wb':'countries','ow':'countries','c2':'country battle','f2':'football','fr':'football','or':'olympics','oa':'olympics','a2':'animals','ar':'animals','p2':'money','pr':'money','ph':'money','bc':'money','wv':'fame battle','wr':'fame race','wt':'fame race','gc':'places','gw':'places','jb':'jobs','jv':'jobs','wl':'records','tp':'trending','iv':'money','bm':'countries','gr':'goat race','so':'stat shootout','st':'usa','gu':'guess'}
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
FOOT=(3,5)   # the places of the two football formats; 1 is a guessing reel, 2 countries, 4 the USA or a guessing reel
def places(P,d): return [(x['k'] if x['k'] in('gr','so','gu') else 'st' if group(x).startswith('usa') or 'USA' in x['_'] else 'c') for x in P['days'][d-1]]
def picks(run,plan,day,slot):
    """what could go out in this place: today's planned topic and the ones planned for the same kind of place in the coming weeks"""
    W=run.state.setdefault('swap',{});lock=run.state.get('lock',[]);done={r.get('topic') for r in run.state['posted'].values()};o=[];tp=0
    by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};kind=places(plan,day)[slot-1]
    for d in range(day,min(len(plan['days']),day+30)+1):
        q=plan['days'][d-1]
        if len(q)<slot or places(plan,d)[slot-1]!=kind: continue
        k=f'{d}-{slot}';x=by.get(W.get(k) or q[slot-1]['_'])
        if d>day and k in lock: continue   # already promised to the viewers for another day
        if not x or x['_'] in done or run.state.get('judge',{}).get(x['_'],{}).get('tries',0)>=3 or x['_'] in [y['_'] for _,y in o]: continue
        if x['k']=='tp':   # the weekly look-ups go in their order
            tp+=1
            if tp>1: continue
        o.append((k,x))
    return o
def short(x):
    """how tomorrow's topic is called at the end of today's reel"""
    n=re.sub(r' (COUNTRY|STATE) BATTLE$| IN THE WORLD$| \([a-z]+\d\)$|^GUESS: ','',x['_']);return n if len(n)<=34 else None
def tomorrow(run,plan,day,slot):
    """the next topic of the same place is chosen now and kept, so that what a reel promises is what comes"""
    if slot in FOOT or day>=len(plan['days']) or len(plan['days'][day])<slot: return None
    k=f'{day+1}-{slot}';L=run.state.setdefault('lock',[])
    if k not in L: swap(run,plan,day+1,slot,datetime.datetime.now(run.TZ),ahead=day);L.append(k);run.state['lock']=L[-12:]
    by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};x=by.get(run.state['swap'].get(k) or plan['days'][day][slot-1]['_']);return x and short(x)
HIT=4   # this many times the usual views
def hits(run,plan,now):
    """reels of the last ten days that did far better than usual, by public views on Facebook"""
    q=urllib.parse.quote(run.TOK);by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};V=[]
    for r in [r for r in run.state['posted'].values() if r.get('facebook') and r.get('at') and r.get('topic') in by][-50:]:
        age=now-datetime.datetime.fromisoformat(r['at'])
        if age<datetime.timedelta(hours=10) or age>datetime.timedelta(days=10): continue
        try: V.append((run.call('GET',f"{run.API}/{r['facebook']}?fields=views&access_token={q}",t=30)['views'],by[r['topic']]))
        except Exception: pass
    if len(V)<6: return []
    m=sorted(v for v,_ in V)[len(V)//2];return [x for v,x in V if v>=max(800,HIT*m)]
def follows(x,H):
    """a second part for what just worked: the same country in another battle, the same kind of ranking"""
    s=0
    for h in H:
        if h['_']==x['_']: continue
        if x['k']=='c2'==h['k'] and {x['a'],x['b']}&{h['a'],h['b']}: s=max(s,14)
        elif x['k']==h['k'] and x['k'] in('wb','ow') and x['r']==h['r']: s=max(s,9)
        elif x['k']=='gu'==h['k'] and x['i'][:-1]==h['i'][:-1]: s=max(s,14)
        elif group(x)==group(h): s=max(s,5)
    return s
def people(x): return set(x.get('p') or [x.get('a'),x.get('b')]) if x['k'] in('gr','so') else set()
PROOF='Up to now the best ones by far (5,000 to 6,000 views) were a ranking of nuclear arsenals, a ranking of the biggest economies and Ghana vs Nigeria. Ordinary ones, about 230 views: fame battles, job pay, movies. Viewers come from everywhere: Nigeria, the UK, the USA, the Philippines, India, South Africa. People watch for their own country and its rivals.'
def swap(run,plan,day,slot,now,ahead=None):
    """the best one waiting goes out: its viral score, what this page's viewers really watched, and some variety. The planned topic takes the other one's place, so nothing is lost or repeated"""
    import viral
    if f'{day}-{slot}' in run.state.get('lock',[]): return   # promised yesterday
    C=picks(run,plan,day,slot)
    if len(C)<2: return
    V=run.state.setdefault('viral',{})
    try: s=scores(run,plan,now)
    except Exception: s={}
    try: H=hits(run,plan,now)
    except Exception: H=[]
    if H: print('did very well lately:',', '.join(h['_'] for h in H),flush=True)
    try: viral.rate([(x['_'],x['_'].title()) for _,x in C],V,'"Versus Atlas", 35-second animated comparison videos (rankings, battles, cartoon football races, guess-the-answer lists) on Facebook and Instagram',PROOF)
    except Exception as e: print('no viral scores:',repr(e)[:80])
    by={x['_']:x for d in plan['days'] for x in d}|{x['_']:x for x in plan['reserve']};old=[by[r['topic']] for r in run.state['posted'].values() if r.get('topic') in by][-9:]
    same=[x for x in old if (x['k'] in('gr','so'))==(slot in FOOT)]
    def worth(z):
        x=z[1];v=viral.score(V,x['_'])+max(-15,min(15,8*s.get(group(x),0)))+follows(x,H)
        if slot not in FOOT: v-=sum(p for p,y in zip((14,7,4),reversed(same)) if KIND.get(y['k'])==KIND.get(x['k'])) if x['k']!='gu' else sum(p for p,y in zip((30,20,12),[y for y in reversed(old) if y['k']=='gu']) if y['i'][:-1]==x['i'][:-1])
        else: v-=sum(5*len(people(x)&people(y)) for y in same[-4:])
        return v
    k,x=max(C,key=worth);print(f"best of {len(C)}: {x['_']} (viral score {viral.score(V,x['_'])})",flush=True);key=f'{day}-{slot}'
    if k!=key: W=run.state['swap'];cur=W.get(key) or plan['days'][day-1][slot-1]['_'];W[key]=x['_'];W[k]=cur
