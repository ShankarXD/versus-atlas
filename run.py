"""Picks the reels that are due, fetches live data, renders, posts to Facebook + Instagram, remembers what was posted.
python3 run.py            normal run (used by GitHub every half hour)
python3 run.py --dry 3 2  render day 3, clip 2 without posting"""
import datetime,json,os,subprocess,sys,time,urllib.parse,pathlib
from zoneinfo import ZoneInfo
CFG=json.load(open('config.json'));API=f"https://graph.facebook.com/{CFG['graph_version']}";TZ=ZoneInfo(CFG['timezone']);ST='state.json'
PAGE,TOK=os.environ.get('FB_PAGE_ID',''),os.environ.get('FB_PAGE_TOKEN','')
state=json.load(open(ST)) if os.path.exists(ST) else dict(start=None,posted={},reserve=0)
def clean(s): return str(s).replace(TOK,'***') if TOK else str(s)
def call(method,url,data=None,headers=(),file=None,t=300):
    cmd=['curl','-sS','-m',str(t),'-X',method,url]
    for h in headers: cmd+=['-H',h]
    if file: cmd+=['--data-binary','@'+file]
    for k,v in (data or {}).items(): cmd+=['--data-urlencode',f'{k}={v}']
    r=subprocess.run(cmd,capture_output=True,text=True)
    try: j=json.loads(r.stdout)
    except Exception: raise RuntimeError(clean(f'bad reply {r.returncode} {r.stdout[:200]} {r.stderr[:200]}'))
    if isinstance(j,dict) and 'error' in j: raise RuntimeError(clean(json.dumps(j['error'])[:500]))
    return j
def retry(f,n=3):
    for i in range(n):
        try: return f()
        except Exception as e:
            print('  attempt',i+1,'failed:',clean(e),flush=True)
            if i==n-1 or '"code": 190' in str(e) or '"code": 368' in str(e): raise
            time.sleep(20*(i+1))
def facebook(mp4,c):
    size=os.path.getsize(mp4)
    def up():
        s=call('POST',f'{API}/{PAGE}/video_reels',dict(upload_phase='start',access_token=TOK))
        call('POST',f"https://rupload.facebook.com/video-upload/{CFG['graph_version']}/{s['video_id']}",headers=[f'Authorization: OAuth {TOK}','offset: 0',f'file_size: {size}','Content-Type: application/octet-stream'],file=mp4);return s['video_id']
    v=retry(up)                      # publishing is retried on the same upload, so a hiccup cannot double-post
    retry(lambda:call('POST',f'{API}/{PAGE}/video_reels',dict(upload_phase='finish',video_id=v,video_state='PUBLISHED',title=c['title'],description=c['text']+'\n\n'+c['tags'],is_ai_generated='true',access_token=TOK)));return v
def cover(v,jpg):
    r=subprocess.run(['curl','-sS','-m','120','-X','POST',f'{API}/{v}/thumbnails','--form-string','is_preferred=true','--form-string','access_token='+TOK,'-F',f'source=@{jpg};type=image/jpeg'],capture_output=True,text=True)
    try: ok=bool(json.loads(r.stdout).get('success'))
    except Exception: ok=False
    print('cover',ok or clean(r.stdout[:300]),flush=True);return ok
def ig_id(): return call('GET',f'{API}/{PAGE}?fields=instagram_business_account&access_token={urllib.parse.quote(TOK)}').get('instagram_business_account',{}).get('id')
def ig_report():
    """says in the log whether Instagram can be reached, never the key itself"""
    if not(PAGE and TOK): return
    for f in('instagram_business_account{username}','connected_instagram_account{username}'):
        try: print(f.split('{')[0],call('GET',f'{API}/{PAGE}?fields={urllib.parse.quote(f)}&access_token={urllib.parse.quote(TOK)}',t=30).get(f.split('{')[0],{}).get('username','none'),flush=True)
        except Exception as e: print(f.split('{')[0],'error',clean(e)[:200],flush=True)
    try:
        d=call('GET',f'{API}/debug_token?input_token={urllib.parse.quote(TOK)}&access_token={urllib.parse.quote(TOK)}',t=30).get('data',{})
        print('instagram permissions:',[g['scope']+(':chosen accounts '+str(len(g['target_ids'])) if 'target_ids' in g else ':all') for g in d.get('granular_scopes',[]) if 'instagram' in g['scope']] or 'none',flush=True)
    except Exception as e: print('permissions not readable',clean(e)[:200],flush=True)
def instagram(mp4,c,ig,thumb):
    size=os.path.getsize(mp4)
    def up():
        m=call('POST',f'{API}/{ig}/media',dict(media_type='REELS',is_ai_generated='true',upload_type='resumable',caption=(c['text']+'\n\n'+' '.join(c['tags'].split()[:5]))[:2150],share_to_feed='true',thumb_offset=thumb,access_token=TOK))
        call('POST',m.get('uri') or f"https://rupload.facebook.com/ig-api-upload/{CFG['graph_version']}/{m['id']}",headers=[f'Authorization: OAuth {TOK}','offset: 0',f'file_size: {size}','Content-Type: application/octet-stream'],file=mp4)
        for _ in range(60):
            s=call('GET',f"{API}/{m['id']}?fields=status_code,status&access_token={urllib.parse.quote(TOK)}")
            if s.get('status_code')=='FINISHED': return m['id']
            if s.get('status_code') in('ERROR','EXPIRED'): raise RuntimeError(clean(s))
            time.sleep(8)
        raise RuntimeError('Instagram is still processing')
    m=retry(up);return retry(lambda:call('POST',f'{API}/{ig}/media_publish',dict(creation_id=m,access_token=TOK))['id'])
def save(msg):
    json.dump(state,open(ST,'w'),indent=0)
    if not os.environ.get('GITHUB_ACTIONS'): return
    for c in(['git','add',ST],['git','commit','-qm',msg]): subprocess.run(c,check=False)
    for _ in range(4):
        if subprocess.run(['git','push','-q']).returncode==0: return
        subprocess.run(['git','pull','-q','--rebase'])
    raise SystemExit('could not save state; stopping so nothing is posted twice')
def make(day,slot):
    import topics as T
    P=json.load(open('plan.json'));cand=[P['days'][(day-1)%len(P['days'])][slot-1]];pathlib.Path('out').mkdir(exist_ok=True)
    while True:
        sp=cand.pop()
        try:
            t=T.topic(sp);json.dump(t,open('out/reel.json','w'),ensure_ascii=False);subprocess.run(['node','render.mjs','reel'],check=True,timeout=2400)
            d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','out/reel.mp4'],capture_output=True,text=True).stdout)
            if not 29.5<=d<=40.5 or os.path.getsize('out/reel.mp4')<2e6: raise RuntimeError(f'bad video {d}s')
            return sp,t,'out/reel.mp4',200
        except Exception as e:
            print('topic skipped:',sp.get('_'),clean(repr(e))[:300],flush=True)
            if state['reserve']>=len(P['reserve']): raise
            cand.append(P['reserve'][state['reserve']]);state['reserve']+=1
def due(now):
    d=(now.date()-datetime.date.fromisoformat(state['start'])).days+1;o=[]
    for i,h in enumerate(CFG['slots'][:CFG['per_day']],1):
        hh,mm=map(int,h.split(':'));at=now.replace(hour=hh,minute=mm,second=0,microsecond=0)
        if at-datetime.timedelta(minutes=CFG['lead_minutes'])<=now and f'{d}-{i}' not in state['posted']: o.append((d,i))
    return o
def main():
    if '--dry' in sys.argv:
        a=sys.argv[sys.argv.index('--dry')+1:];sp,t,f,_=make(int(a[0]),int(a[1]));print(sp['_'],'|',sp['t'],'\n---\n'+t['caption']['text']+'\n\n'+t['caption']['tags']);return
    if '--insta' in sys.argv: # an earlier reel, Instagram only
        a=sys.argv[sys.argv.index('--insta')+1:];k=f'{int(a[0])}-{int(a[1])}';rec=state['posted'].setdefault(k,{})
        if rec.get('instagram'): raise SystemExit('already on Instagram')
        ig=ig_id()
        if not ig: ig_report();raise SystemExit('Instagram is not reachable with this key yet')
        sp,t,mp4,th=make(int(a[0]),int(a[1]));rec['instagram']=instagram(mp4,t['caption'],ig,th);print('instagram',rec['instagram'],flush=True);save(f'{k} on Instagram')
        try: print('link',call('GET',f"{API}/{rec['instagram']}?fields=permalink&access_token={urllib.parse.quote(TOK)}")['permalink'],flush=True)
        except Exception as e: print(clean(e))
        return
    if '--check' in sys.argv:
        ig_report()
        n=len(due(datetime.datetime.now(TZ))) if state['start'] else 6;go=int(bool(PAGE and TOK and n));print('due',n,'ready',bool(PAGE and TOK));open(os.environ.get('GITHUB_OUTPUT','/dev/null'),'a').write(f'go={go}\n');return
    if not(PAGE and TOK): print('Waiting for FB_PAGE_ID and FB_PAGE_TOKEN secrets.');return
    now=datetime.datetime.now(TZ)
    if not state['start']: state['start']=str(now.date())
    for n in range(2):                       # catch up two at most per run
        if n: time.sleep(600)
        if not post_next(): return
def post_next():
    now=datetime.datetime.now(TZ)
    todo=due(now)
    if not todo: print('Nothing due.');return False
    if len(todo)>1: # after an outage the rest follow on later runs, never a burst
        print(len(todo),'due; posting one now')
    d,i=todo[0];ig=None
    try: ig=retry(ig_id)
    except Exception as e: print('instagram link not readable, Facebook only:',clean(e),flush=True)
    sp,t,mp4,th=make(d,i);c=t['caption'];rec=dict(topic=sp['_'],at=now.isoformat(timespec='minutes'));err=[]
    for name,fn in(('facebook',lambda:facebook(mp4,c)),('instagram',lambda:instagram(mp4,c,ig,th) if ig else None)):
        try: rec[name]=fn();print(name,rec[name],flush=True)
        except Exception as e: err.append(f'{name}: {clean(e)}')
    if rec.get('facebook') and os.path.exists('out/reel.jpg'):
        for k in range(4):
            time.sleep(20*k)
            if cover(rec['facebook'],'out/reel.jpg'): rec['cover']=1;break
    if rec.get('facebook') or rec.get('instagram'): state['posted'][f'{d}-{i}']=rec
    if err: state['last_error']=err
    save(f"Day {d} clip {i}: {sp['_']}")
    if err: raise SystemExit('\n'.join(err))
    return len(todo)>1
main()
