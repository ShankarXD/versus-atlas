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
import bare
def retry(f,n=3):
    for i in range(n):
        try: return f()
        except Exception as e:
            print('  attempt',i+1,'failed:',clean(e),flush=True)
            if i==n-1 or '"code": 190' in str(e) or '"code": 368' in str(e): raise
            time.sleep(20*(i+1))
def facebook(mp4,c):
    size=os.path.getsize(bare.bare(mp4))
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
# ---- breathing room: nothing new on the page until the last post has had about two hours to itself
GAP=datetime.timedelta(minutes=CFG.get('gap_minutes',115))
def last_out(): return max((datetime.datetime.fromisoformat(r['at']) for g in('posted','cards') for r in state.get(g,{}).values() if r.get('at')),default=datetime.datetime(2020,1,1,tzinfo=TZ))
def clock(h,day=None):
    n=day or datetime.datetime.now(TZ);hh,mm=map(int,h.split(':'));return n.replace(hour=hh,minute=mm,second=0,microsecond=0)
def hold(at):
    """the film is ready: wait for its exact time, and for the last post to have had its two hours"""
    at=max(at,last_out()+GAP);w=(at-datetime.datetime.now(TZ)).total_seconds()
    if w>0: print(f'ready, waiting {w/60:.0f} min until {at:%H:%M} New York time',flush=True);time.sleep(min(w,5400))
class Waiting(Exception):
    """Instagram has the video but is not done with it; the next check publishes it"""
def ig_status(m): return call('GET',f"{API}/{m}?fields=status_code,status&access_token={urllib.parse.quote(TOK)}",t=60)
def ig_publish(ig,m): return retry(lambda:call('POST',f'{API}/{ig}/media_publish',dict(creation_id=m,access_token=TOK))['id'])
def instagram(mp4,c,ig,thumb):
    """Instagram sometimes hangs on an upload. So a second and third copy are sent after a while, each made or sent another way; the first one ready is published, the others are left to expire."""
    M=[];last='';base=['ffmpeg','-y','-v','error','-i',mp4];end=['-c:a','aac','-b:a','128k','-ar','48000','-use_editlist','0','-movflags','+faststart']
    def file(n):
        f='out/ig0.mp4' if n==0 else 'out/ig1.mp4'
        try:
            if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(mp4): subprocess.run(base+(['-c:v','copy'] if n==0 else ['-c:v','libx264','-preset','medium','-crf','21','-maxrate','8M','-bufsize','16M','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-bf','2','-g','120','-flags','+cgop'])+end+[f],check=True,timeout=1500)
            return bare.bare(f)
        except Exception as e: print('  instagram copy as it is:',clean(e)[:120],flush=True);return bare.bare(mp4)
    def link(f):
        m=call('POST',f'{API}/{ig}/media',dict(media_type='REELS',is_ai_generated='true',video_url=public(f,'reel.mp4'),caption=(c['text']+'\n\n'+' '.join(c['tags'].split()[:5]))[:2150],share_to_feed='true',thumb_offset=thumb,access_token=TOK));return m['id']
    def up(mp4):
        size=os.path.getsize(mp4)
        m=call('POST',f'{API}/{ig}/media',dict(media_type='REELS',is_ai_generated='true',upload_type='resumable',caption=(c['text']+'\n\n'+' '.join(c['tags'].split()[:5]))[:2150],share_to_feed='true',thumb_offset=thumb,access_token=TOK))
        call('POST',m.get('uri') or f"https://rupload.facebook.com/ig-api-upload/{CFG['graph_version']}/{m['id']}",headers=[f'Authorization: OAuth {TOK}','offset: 0',f'file_size: {size}','Content-Type: application/octet-stream'],file=mp4);return m['id']
    for n in range(3):
        f=file(n)
        try: M.append(link(f) if n==2 else retry(lambda:up(f)))
        except Exception as e:
            if n<2: raise
            print('  instagram by link',clean(e)[:200],flush=True);M.append(retry(lambda:up(f)))
        print('  instagram copy',n+1,'sent',round(os.path.getsize(f)/1e6),'MB',flush=True)
        for _ in range(24):
            time.sleep(10)
            for m in list(M):
                try: s=ig_status(m)
                except Exception as e: last=clean(e);continue
                last=f"{s.get('status_code')} {clean(s.get('status',''))[:160]}"
                if s.get('status_code')=='FINISHED': return ig_publish(ig,m)
                if s.get('status_code') in('ERROR','EXPIRED'): print('  instagram refused a copy:',last,flush=True);M.remove(m)
            if not M: break
    if not M: raise RuntimeError('Instagram refused the video: '+last)
    print('  instagram still busy:',last,flush=True);raise Waiting(','.join(M))
def quiet(now):
    """the middle of a long gap, in the American day: the last post had more than two hours, the next is more than two hours away"""
    r=datetime.timedelta(minutes=130);S=[clock(h,now) for h in CFG['slots'][:CFG['per_day']]+CFG.get('cards',[])]
    d=(now.date()-datetime.date.fromisoformat(state['start'])).days+1
    if any(clock(h,now)<=now and f'{d}-{i}' not in state['posted'] for i,h in enumerate(CFG['slots'][:CFG['per_day']],1)): return False   # a late reel goes first
    return 11<=now.hour<=23 and now-last_out()>=r and all(at<=now or at-now>=r for at in S)
def ig_settle(go=False):
    """what Instagram was still processing last time. go: publish one that is ready now, in the picture's place. Otherwise only in the middle of a long gap, never on top of another reel"""
    now=datetime.datetime.now(TZ);done=0;sent=None
    for k,rec in list(state['posted'].items()):
        w=rec.get('igwait')
        if not w or rec.get('instagram'): continue
        ig=ig_id();keep=[]
        for m in w:
            try: s=ig_status(m).get('status_code')
            except Exception as e: print('instagram check',clean(e)[:200],flush=True);keep.append(m);continue
            if s=='FINISHED' and (sent or not(go or quiet(now))): keep.append(m)
            elif s=='FINISHED':
                try: rec['instagram']=ig_publish(ig,m);sent=k;print('instagram, finished late:',k,rec['instagram'],flush=True)
                except Exception as e: print('instagram publish',clean(e)[:200],flush=True);keep=[m]
                break
            if s=='IN_PROGRESS': keep.append(m)
        if rec.get('instagram') or not keep or now-datetime.datetime.fromisoformat(rec.get('igat',rec.get('at',now.isoformat())))>datetime.timedelta(hours=22): rec.pop('igwait',None)
        else: rec['igwait']=keep
        done=1
    if done: save('Instagram catch-up')
    return sent
def save(msg):
    json.dump(state,open(ST,'w'),indent=0)
    if not os.environ.get('GITHUB_ACTIONS'): return
    for c in(['git','add',ST],['git','-c','user.name=versus-atlas-bot','-c','user.email=bot@users.noreply.github.com','commit','-qm',msg]): subprocess.run(c,check=False)
    for _ in range(4):
        if subprocess.run(['git','push','-q']).returncode==0: return
        subprocess.run(['git','pull','-q','--rebase'])
    raise SystemExit('could not save state; stopping so nothing is posted twice')
class Hold(Exception):
    """nothing goes out now: no film has 90 points, or no judge had time"""
def make(day,slot,live=False,name=None):
    import topics as T
    P=json.load(open('plan.json'))
    if live:
        import learn;learn.swap(sys.modules[__name__],P,day,slot,datetime.datetime.now(TZ))
    sp=P['days'][(day-1)%len(P['days'])][slot-1];nm=state.get('swap',{}).get(f'{day}-{slot}')
    nm=name or nm
    if nm: sp=next((x for d in [*P['days'],P['reserve']] for x in d if x['_']==nm),sp)
    import orders;born=time.time();again=name and not live;test='--dry' in sys.argv;B=state.setdefault('judge',{});go=0;t=None;best=None
    when=clock(slots(day)[slot-1]) if live else None
    cand=[sp];pathlib.Path('out').mkdir(exist_ok=True)
    while True:
        sp=cand.pop()
        try:
            new=not go
            if new: t=T.topic(sp)
            if new and not name:
                try:
                    import learn
                    if (n:=learn.tomorrow(sys.modules[__name__],P,day,slot) if live else slot not in learn.FOOT and learn.short(P['days'][day][slot-1])): t['next']=n
                except Exception as e: print('no word about tomorrow:',repr(e)[:80])
            if new and not again and not test and sp['_'] in B: go=B[sp['_']]['tries'];orders.rework(t,B[sp['_']],go)   # sent back in an earlier run
            json.dump(t,open('out/reel.json','w'),ensure_ascii=False);subprocess.run(['node','render.mjs','reel'],check=True,timeout=3600)
            d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','out/reel.mp4'],capture_output=True,text=True).stdout)
            q=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,avg_frame_rate','-of','json','out/reel.mp4'],capture_output=True,text=True).stdout)['streams'][0];a,b=map(int,q['avg_frame_rate'].split('/'));print('film',q['width'],'x',q['height'],round(a/b,2),'fps',round(d,1),'s',round(os.path.getsize('out/reel.mp4')/1e6),'MB',flush=True)
            if (q['width'],q['height'])!=(1080,1920) or abs(a/b-60)>.5: raise RuntimeError(f'wrong format {q}')
            if not (19.5<=d<=29.5 if t.get('short') else 29.5<=d<=40.5) or os.path.getsize('out/reel.mp4')<2e6: raise RuntimeError(f'bad video {d}s')
            if again: return sp,t,'out/reel.mp4',200   # a film that is out already
            try: import learn;proof=learn.PROOF
            except Exception: proof=''
            v=orders.judged(t,sp,'out/reel.mp4',proof) if os.environ.get('GEMINI_API_KEY') else None
            if not v: raise Hold('the judge had no time')
            import jury,copy,shutil
            if not test and v['score']>=80 and not v.get('broken') and (not best or v['score']>best[0]):   # the best so far is kept beside, its place today may not stay empty
                best=(v['score'],sp,copy.deepcopy(t));shutil.copy('out/reel.mp4','out/best.mp4');best+=(os.path.exists('out/reel.jpg') and shutil.copy('out/reel.jpg','out/best.jpg'),)
            left=(when-datetime.datetime.now(TZ)).total_seconds()/60 if when else 999
            if best and not v['passed'] and (best[0]>=jury.need(when) or left<12):
                print(f'its time has come: the best there is goes out with {best[0]}',flush=True);shutil.copy('out/best.mp4','out/reel.mp4');best[3] and shutil.copy('out/best.jpg','out/reel.jpg');best[2]['score']=best[0];B.pop(best[1]['_'],None);return best[1],best[2],'out/reel.mp4',200
            if v['passed']: B.pop(sp['_'],None);t['score']=v['score'];return sp,t,'out/reel.mp4',200
            go+=1
            if test:
                if go>1: return sp,t,'out/reel.mp4',200
                print('a test: made again once');t['caption']=t.pop('caption0',t['caption']);orders.rework(t,v,go);cand.append(sp);continue
            B[sp['_']]=dict(tries=go,score=v['score'],commands=v['commands'],new=v['new'],leaves_at=v['leaves_at']);[B.pop(x) for x in list(B)[:-80]];save(f"{sp['_']}: judge {v['score']}, "+('made again' if go<orders.TRIES else 'let go for now'))
            if go<orders.TRIES:
                if time.time()-born>125*60: raise Hold('no film reached 90 in this run, the next one goes on')
                t['caption']=t.pop('caption0',t['caption']);orders.rework(t,v,go);cand.append(sp);continue
            if not live: raise Hold('three tries under 90')
            go=0;k=f'{day}-{slot}';L=state.get('lock',[])   # the next best topic takes this place
            if k in L: L.remove(k)
            learn.swap(sys.modules[__name__],P,day,slot,datetime.datetime.now(TZ));nm=state.get('swap',{}).get(k);nx=next((x for d in [*P['days'],P['reserve']] for x in d if x['_']==nm),None)
            if time.time()-born>125*60: raise Hold('no film reached 90 in this run, the next one goes on')
            if not nx or B.get(nx['_'],{}).get('tries',0)>=orders.TRIES: raise RuntimeError('three tries under 90')
            cand.append(nx)
        except Hold: raise
        except Exception as e:
            go=0;print('topic skipped:',sp.get('_'),clean(repr(e))[:300],flush=True)
            if state['reserve']>=len(P['reserve']): raise
            done={x.get('topic') for x in state['posted'].values()}
            while P['reserve'][state['reserve']]['_'] in done: state['reserve']+=1
            cand.append(P['reserve'][state['reserve']]);state['reserve']+=1
def ig_missing(now):
    """a reel of the last day that Instagram never finished: it gets one fresh try, in place of a result picture"""
    for k,rec in reversed(list(state['posted'].items())):
        if rec.get('facebook') and not rec.get('instagram') and rec.get('at') and not rec.get('igagain') and datetime.timedelta(hours=3)<=now-datetime.datetime.fromisoformat(rec['at'])<=datetime.timedelta(hours=26): return k
def ig_again():
    k=ig_missing(datetime.datetime.now(TZ))
    if not k: return
    rec=state['posted'][k];rec['igagain']=1;save(f'{k}: one more try on Instagram');ig=ig_id()
    if not ig: return
    sp,t,mp4,th=make(*map(int,k.split('-')),name=rec['topic'])
    if sp['_']!=rec['topic']: return
    try: rec['instagram']=instagram(mp4,t['caption'],ig,th);rec.pop('igwait',None);print('instagram, second try',rec['instagram'],flush=True)
    except Waiting as e: rec['igwait']=rec.get('igwait',[])+str(e).split(',');rec['igat']=datetime.datetime.now(TZ).isoformat()
    except Exception as e: print('instagram second try',clean(e)[:300],flush=True)
    save(f'{k} on Instagram');return rec.get('instagram') and k
def slots(d):
    """the reel times of a day; days up to the one named in \"until\" keep their old times"""
    for k,v in CFG.get('until',{}).items():
        if d<=int(k): return v
    return CFG['slots'][:CFG['per_day']]
def due(now):
    if last_out()+GAP>now+datetime.timedelta(minutes=CFG['lead_minutes']): return []   # too close to the last post, a later check takes it
    d=(now.date()-datetime.date.fromisoformat(state['start'])).days+1;o=[]
    for i,h in enumerate(slots(d),1):
        hh,mm=map(int,h.split(':'));at=now.replace(hour=hh,minute=mm,second=0,microsecond=0)
        if at-datetime.timedelta(minutes=CFG['lead_minutes'])<=now and f'{d}-{i}' not in state['posted']: o.append((d,i))
    return o
# ---- result cards: a picture with the final table, some time after the reel
def card_due(now):
    """the newest card slot that is due. Older ones are let go, never posted in a burst"""
    d=(now.date()-datetime.date.fromisoformat(state['start'])).days+1;o=None
    for i,h in enumerate(CFG.get('cards',[]),1):
        hh,mm=map(int,h.split(':'));at=now.replace(hour=hh,minute=mm,second=0,microsecond=0)
        if at-datetime.timedelta(minutes=25)<=now<=at+datetime.timedelta(minutes=40): o=(d,i)
    if not o or f'{o[0]}-{o[1]}' in state.get('cards',{}): return None
    if last_out()+GAP>now+datetime.timedelta(minutes=25) or due(now): return None   # a reel goes first, a picture never crowds it
    used={x.get('topic') for x in state.get('cards',{}).values()}
    for k,rec in reversed(list(state['posted'].items())):
        if rec.get('topic') and not rec['topic'].startswith(('GOAT RACE','GUESS:')) and rec.get('at') and rec['topic'] not in used and rec.get('facebook'):
            age=now-datetime.datetime.fromisoformat(rec['at'])
            if datetime.timedelta(minutes=55)<=age<=datetime.timedelta(days=2): return o+(rec['topic'],)
    return None
def make_card(name):
    import topics as T
    P=json.load(open('plan.json'));sp=next(x for x in [y for d in P['days'] for y in d]+P['reserve'] if x['_']==name);pathlib.Path('out').mkdir(exist_ok=True)
    at=next((x.get('made',x['at']) for x in state['posted'].values() if x.get('topic')==name and x.get('at')),None)
    if at: T.TR.DAY=datetime.datetime.fromisoformat(at).astimezone(datetime.timezone.utc).date()
    t=T.topic(sp);json.dump(t,open('out/result.json','w'),ensure_ascii=False);subprocess.run(['node','render.mjs','result','card'],check=True,timeout=300)
    f='out/result.card.jpg';q=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',f],capture_output=True,text=True).stdout)['streams'][0]
    if (q['width'],q['height'])!=(1440,1800) or os.path.getsize(f)<120000: raise RuntimeError(f'bad card {q}')
    return f,T.card(t,json.load(open('out/result.rows.json')),sp)
def fb_photo(jpg,c):
    def up():
        r=subprocess.run(['curl','-sS','-m','180','-X','POST',f'{API}/{PAGE}/photos','--form-string','published=false','--form-string','access_token='+TOK,'-F',f'source=@{jpg};type=image/jpeg'],capture_output=True,text=True)
        try: return json.loads(r.stdout)['id']
        except Exception: raise RuntimeError(clean(f'photo upload {r.returncode} {r.stdout[:300]} {r.stderr[:200]}'))
    p=retry(up);d={'message':c['text']+'\n\n'+c['tags'],'attached_media[0]':json.dumps(dict(media_fbid=p)),'access_token':TOK}
    for n in range(3):
        try: return call('POST',f'{API}/{PAGE}/feed',d)['id'],p
        except Exception as e: # a clear refusal is safe to repeat; a lost reply is not, it may have gone out
            print('  publish',clean(e),flush=True)
            if 'bad reply' in str(e): return 'reply lost',p
            if n==2: raise
            time.sleep(20*(n+1))
def public(jpg,name='card.jpg'):
    """Instagram only takes a picture from a web address: put it alone on the media branch"""
    g=lambda *a,i=None:subprocess.run(['git',*a],input=i,capture_output=True,text=True,check=True).stdout.strip()
    b=g('hash-object','-w',jpg);t=g('mktree',i=f'100644 blob {b}\t{name}\n');k=g('-c','user.name=versus-atlas-bot','-c','user.email=bot@users.noreply.github.com','commit-tree',t,'-m','file for Instagram');g('push','-q','-f','origin',f'{k}:refs/heads/media');return f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{k}/{name}"
def ig_photo(jpg,c,ig,fb):
    urls=[]
    try: urls.append(public(jpg))
    except Exception as e: print('  media branch',clean(e)[:200],flush=True)
    try: urls.append(call('GET',f'{API}/{fb}?fields=images&access_token={urllib.parse.quote(TOK)}')['images'][0]['source'])
    except Exception as e: print('  facebook copy',clean(e)[:200],flush=True)
    last='no address'
    for u in urls:
        try:
            m=call('POST',f'{API}/{ig}/media',dict(image_url=u,caption=(c['text']+'\n\n'+c['tags'])[:2150],access_token=TOK))['id']
            for _ in range(30):
                time.sleep(4);s=ig_status(m)
                if s.get('status_code')=='FINISHED': return ig_publish(ig,m)
                if s.get('status_code') in('ERROR','EXPIRED'): raise RuntimeError(clean(s))
            raise RuntimeError('still processing')
        except Exception as e: last=clean(e);print('  instagram picture',last[:300],flush=True)
    raise RuntimeError(last)
def post_card(w=None):
    now=datetime.datetime.now(TZ);timed=not w;w=w or card_due(now)
    if not w: return
    d,i,name=w;K=state.setdefault('cards',{});key=f'{d}-{i}';rec=dict(topic=name,at=now.isoformat(timespec='minutes'))
    try: f,c=make_card(name)
    except Exception as e: # data source down: leave this slot out rather than block the reels
        print('card skipped:',name,clean(repr(e))[:300],flush=True);K[key]=dict(topic=name,skipped=1);save(f'Card {key} skipped');return
    if timed: hold(clock(CFG['cards'][i-1],now));rec['at']=datetime.datetime.now(TZ).isoformat(timespec='minutes')
    try: rec['facebook'],ph=fb_photo(f,c);print('card on facebook',rec['facebook'],flush=True)
    except Exception as e: print('card facebook',clean(e)[:300],flush=True);K[key]=dict(topic=name,skipped=1,error=clean(e)[:200]);save(f'Card {key} not posted');return
    K[key]=rec;save(f'Card {key}: {name}')   # remembered before Instagram, so nothing is posted twice
    try:
        ig=retry(ig_id);late=timed and ig and (ig_settle(True) or ig_again())   # Instagram was slow with a reel: that reel takes this place there
        if late: rec['igreel']=late;print('instagram: the reel',late,'instead of the picture',flush=True)
        elif ig: rec['instagram']=ig_photo(f,c,ig,ph);print('card on instagram',rec['instagram'],flush=True)
    except Exception as e: rec['error']='instagram: '+clean(e)[:200];print(rec['error'],flush=True)
    for n,q in(('facebook','permalink_url'),('instagram','permalink')):
        try: print('link',call('GET',f"{API}/{rec[n]}?fields={q}&access_token={urllib.parse.quote(TOK)}")[q],flush=True)
        except Exception: pass
    save(f'Card {key} done')
def main():
    if '--dry' in sys.argv:
        a=sys.argv[sys.argv.index('--dry')+1:];sp,t,f,_=make(int(a[0]),int(a[1]));print(sp['_'],'|',sp['t'],'\n---\n'+t['caption']['text']+'\n\n'+t['caption']['tags']);return
    if '--pick' in sys.argv: # test only: which topic would go out
        import learn;a=sys.argv[sys.argv.index('--pick')+1:];P=json.load(open('plan.json'));learn.swap(sys.modules[__name__],P,int(a[0]),int(a[1]),datetime.datetime.now(TZ));V=state.get('viral',{})
        for n,v in sorted(V.items(),key=lambda q:-q[1][0]): print(v[0],n)
        return
    if '--card' in sys.argv: # test only
        a=sys.argv[sys.argv.index('--card')+1:];f,c=make_card(state['posted'][f'{int(a[0])}-{int(a[1])}']['topic']);print(c['text']+'\n\n'+c['tags']);return
    if '--cardnow' in sys.argv: # the card of an earlier reel, straight away
        a=sys.argv[sys.argv.index('--cardnow')+1:];name=state['posted'][f'{int(a[0])}-{int(a[1])}']['topic']
        if name in {x.get('topic') for x in state.get('cards',{}).values()}: raise SystemExit('already posted')
        post_card((f'extra-{int(a[0])}',int(a[1]),name));return
    if '--insta' in sys.argv: # an earlier reel, Instagram only
        a=sys.argv[sys.argv.index('--insta')+1:];k=f'{int(a[0])}-{int(a[1])}';rec=state['posted'].setdefault(k,{})
        if rec.get('instagram'): raise SystemExit('already on Instagram')
        ig=ig_id()
        if not ig: ig_report();raise SystemExit('Instagram is not reachable with this key yet')
        sp,t,mp4,th=make(int(a[0]),int(a[1]),name=rec.get('topic'));
        try: rec['instagram']=instagram(mp4,t['caption'],ig,th)
        except Waiting as e: rec['igwait']=str(e).split(',');rec['igat']=datetime.datetime.now(TZ).isoformat();state.pop('last_error',None);save(f'{k} waiting for Instagram');return
        rec.pop('igwait',None);state.pop('last_error',None);print('instagram',rec['instagram'],flush=True);save(f'{k} on Instagram')
        try: print('link',call('GET',f"{API}/{rec['instagram']}?fields=permalink&access_token={urllib.parse.quote(TOK)}")['permalink'],flush=True)
        except Exception as e: print(clean(e))
        return
    if '--check' in sys.argv:
        ig_report()
        if PAGE and TOK:
            try: ig_settle()
            except Exception as e: print('instagram catch-up',clean(e)[:200],flush=True)
        n=len(due(datetime.datetime.now(TZ))) if state['start'] else CFG['per_day'];n+=bool(state['start'] and card_due(datetime.datetime.now(TZ)));go=int(bool(PAGE and TOK and n));print('due',n,'ready',bool(PAGE and TOK));open(os.environ.get('GITHUB_OUTPUT','/dev/null'),'a').write(f'go={go}\n');return
    if not(PAGE and TOK): print('Waiting for FB_PAGE_ID and FB_PAGE_TOKEN secrets.');return
    if '--now' in sys.argv: # one planned reel straight away, outside the timetable
        a=sys.argv[sys.argv.index('--now')+1:];k=(int(a[0]),int(a[1]))
        if f'{k[0]}-{k[1]}' in state['posted']: raise SystemExit('already posted')
        post_next([k]);return
    now=datetime.datetime.now(TZ)
    if not state['start']: state['start']=str(now.date())
    post_next()                              # one per run; missed ones follow about two hours apart, never in a burst
    post_card()
def post_next(todo=None):
    now=datetime.datetime.now(TZ)
    live=not todo;todo=todo or due(now)
    if not todo: print('Nothing due.');return False
    if len(todo)>1: # after an outage the rest follow on later runs, never a burst
        print(len(todo),'due; posting one now')
    d,i=todo[0];ig=None
    try: ig=retry(ig_id)
    except Exception as e: print('instagram link not readable, Facebook only:',clean(e),flush=True)
    try: sp,t,mp4,th=make(d,i,live)
    except Hold as e: print('nothing goes out now:',e,flush=True);save(f'Day {d} clip {i}: waiting for a film with 90 points');return False
    c=t['caption'];rec=dict(topic=sp['_'],judge=t.get('score'),made=now.isoformat(timespec='minutes'));err=[]
    if live: hold(clock(slots(d)[i-1],now))
    rec['at']=datetime.datetime.now(TZ).isoformat(timespec='minutes')
    for name,fn in(('facebook',lambda:facebook(mp4,c)),('instagram',lambda:instagram(mp4,c,ig,th) if ig else None)):
        try: rec[name]=fn();print(name,rec[name],flush=True)
        except Waiting as e: rec['igwait']=str(e).split(',');rec['igat']=datetime.datetime.now(TZ).isoformat()
        except Exception as e: err.append(f'{name}: {clean(e)}')
    if rec.get('facebook') and os.path.exists('out/reel.jpg'):
        for k in range(4):
            time.sleep(20*k)
            if cover(rec['facebook'],'out/reel.jpg'): rec['cover']=1;break
    if rec.get('facebook') or rec.get('instagram'): state['posted'][f'{d}-{i}']=rec
    if err: state['last_error']=err
    else: state.pop('last_error',None)
    save(f"Day {d} clip {i}: {sp['_']}")
    if err: raise SystemExit('\n'.join(err))
    return len(todo)>1
main()
