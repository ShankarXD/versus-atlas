"""The judge sits behind the camera: a film under 90 of 100 is made again by his commands, with a new opening and, where it helps, as the short version."""
import json,os,re,time
import jury,numcheck
TRIES=3;ASK=dict(type='array',items=jury._s)
def truth(t):
    """every figure and name of the film, for the writer and for the number check"""
    import topics as T
    if 'vs' in t: a,b=[x['n'] for x in t['vs']];return f"{t['title']} {t['sub']}. "+' '.join(f"{x['t']}: {a} {T.F(x['a'],x['fmt'])}, {b} {T.F(x['b'],x['fmt'])}." for x in t['rounds'])
    if 'items' in t: return f"{t['title']} {t['sub']}. "+' '.join(f"{i}. {x['n']} {T.F(x['v'][-1],t['fmt'])}." for i,x in enumerate(sorted(t['items'],key=lambda d:-d['v'][-1])[:10],1))
    if 'rows' in t: return f"{t['q']}? "+' '.join(f"{x['n']}: {x['a']}." for x in t['rows'])
    return json.dumps({k:t[k] for k in('title','sub','pl','rounds','ask') if k in t},ensure_ascii=False)[:5000]
def winner(t):
    if 'vs' in t: a,b=t['vs'];k=sum((x['a']>x['b'])-(x['a']<x['b']) for x in t['rounds']);return None if not k else (a if k>0 else b)['n']
    if 'items' in t: return max(t['items'],key=lambda d:d['v'][-1])['n']
def rework(t,v,n,log=print):
    """change the film's plan by the commands. n: which attempt this was"""
    F=truth(t);w=winner(t);old=t.get('hookline') or ' '.join(t.get('hook') or []);two=isinstance(t.get('hook'),list) and len(t['hook'])==2 and t['template']!='towers'
    t['orders']=v['commands'];t['seed']=t['seed']+n*101;slow=re.search(r'fast|pace|pacing|shorten|slow|length|tighten|cut ',' '.join(v['commands']),re.I)
    if slow and not t.get('short') and not t.get('cap') and t['template'] in('versus','columns','pie','race','bubbles'):
        t['short']=True
        while 'rounds' in t and len(t['rounds'])>5: t['rounds'].pop(1)
        log('  now the short version')
    p=f"""An animated comparison video was sent back by the judge: {v['score']} of 100, it needs 90. Strangers leave: {v.get('leaves_at','')}
His commands: {' | '.join(v['commands'])}
Everything in it, and all of it is true: {F}
The opening now: "{old}" / spoken "{t.get('hooksay','')}". His idea: "{v['new'].get('hook_on_screen','')}" / "{v['new'].get('first_line','')}".
Write a stronger opening that makes a stranger pick a side or doubt what he knows in one second.
screen: {'two lines, each at most 18 letters' if two else 'one line of at most 24 letters, as the only entry'}. spoken: at most 14 words, a whole thought, no full stop at the end.
Strict: only what the facts above prove, no other number, name, reason or claim. Never say or hint who wins{f' (never the word {w})' if w and 'vs' not in t else ''}. No "you won't believe", no asking for likes, shares or follows."""
    try: a,m=jury.ask([dict(text=p)],jury._o(screen=ASK,spoken=jury._s),.9,big=True,wait=240)
    except jury.NoVerdict: log('  no new opening');return
    c=lambda s:re.sub(r'\s+',' ',str(s).replace('—',', ').replace('’',"'").replace('"','')).strip(' .');S=[c(x).upper() for x in a['screen'] if c(x)];say=c(a['spoken']);bad=lambda s:not numcheck.true(s,F+' '+old) or re.search(r'\b(follow|share|subscribe|comment|believe)\b',s,re.I) or 'vs' not in t and w and w.lower() in s.lower()
    if say and not bad(say) and 3<=len(say.split())<=18 and 'hooksay' in t and not t.get('cap'): t['hooksay']=say
    if len(S)==(2 if two else 1) and not any(bad(s) or len(s)>(20 if two else 28) for s in S):
        if two: t['hook']=S
        elif t.get('hookline'): t['hookline']=S[0]
    log('  new opening:',t.get('hookline') or t.get('hook'),'|',t.get('hooksay'),f'({m})')
def judged(t,sp,mp4,proof=''):
    """-> verdict, or None when no judge had time. The caption gets the words people search for"""
    try: L=' '.join(x['t'] for x in json.load(open('out/reel.say.json')))
    except Exception: L=''
    c=t['caption'];m=dict(page='Versus Atlas',niche='animated comparisons: countries, money, animals, football legends, guess the answer',title=c['title'],caption=c['text'],tags=c['tags'],script=L or truth(t)[:600],min=18,max=42,proof=proof)
    try: v,k=jury.one(mp4,m,'out/reel.jpg' if os.path.exists('out/reel.jpg') else None)
    except jury.NoVerdict as e: print('no verdict, nothing goes out without one:',e,flush=True);return None
    print(jury.show(v),flush=True)
    if k: t['caption']=dict(c,text=m['caption'],tags=' '.join(m['tags']));t['caption0']=t.get('caption0') or c
    return v
