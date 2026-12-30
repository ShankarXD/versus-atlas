"""GUESS THE ANSWERS: eight everyday things, eight answers under a scratch layer. The bank is guess.txt.
python3 guess.py check   reads the Wikipedia page of every single line; a list is used only when all its lines were confirmed (guess_ok.json)"""
import json,os,re,sys,random,time,urllib.parse,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));OK=os.path.join(HERE,'guess_ok.json')
PEOPLE=dict(ITALY='Ital',JAPAN='Japan',MEXICO='Mexic',SPAIN='Spain|Spanish',CHINA='Chin',VIETNAM='Vietnam',SWITZERLAND='Swi[st]',CANADA='Canad',GREECE='Gree[ck]',PHILIPPINES='Philippine|Filipino',THAILAND='Thai',HUNGARY='Hungar',NETHERLANDS='Netherlands|Dutch',PORTUGAL='Portug',BRAZIL='Brazil',AUSTRALIA='Austral',GERMANY='German',FRANCE='France|French',ROMANIA='Romania',INDIA='India',SWEDEN='Swed',FINLAND='Fin[nl]',DENMARK='Den?[mn]',IRELAND='Ireland|Irish',AUSTRIA='Austria',PERU='Peru',CAMBODIA='Cambodia',JORDAN='Jordan',CHILE='Chile',POLAND='Poland|Polish')
def bank():
    o={};c=None
    for l in open(os.path.join(HERE,'guess.txt'),encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if ';' not in l.split('|')[0] and l.count('|')==4 and ';' not in l: i,t,q,e,k=l.split('|');c=o[i]=dict(id=i,title=t,q=q,em=code(e),kind=k,rows=[]);continue
        p=l.split(';');n,e,a,cc,pg=p[:5];need=';'.join(p[5:]) or PEOPLE.get(a) or re.escape(a.title())
        m=re.search(r'\s*([^\x00-\x7f]+)$',a);ae=code(m[1]) if m else '';a=a[:m.start()] if m else a
        c['rows'].append(dict(n=n,**({'cc':e[5:]} if e[:5]=='flag:' else {'em':code(e)}),a=a,**({'acc':cc} if cc!='-' else {}),**({'aem':ae} if ae else {}),page=pg,need=need))
    return o
def code(e): return '-'.join(f'{ord(ch):x}' for ch in e.strip()).removesuffix('-fe0f')
name=lambda b,L: f"GUESS: {b['title'].rstrip('?')} ({b['id']})"
def ok(): return json.load(open(OK)) if os.path.exists(OK) else {}
def build(sp,sd,TP):
    b=bank()[sp['i']]
    if b['id'] not in ok(): raise ValueError('not confirmed yet')
    r=random.Random(sd);rows=[{k:v for k,v in x.items() if k not in('page','need')} for x in b['rows']];n=len(rows)
    ask=r.choice(['How many did you get?','Which one did you miss?','Did you get all eight?','What was your score?']);last=rows[-1]['n'];hard=TP.proper(last) if last!='?' else 'the last one'
    tags=dict(country='#geography #trivia #quiz #guess #didyouknow',flag='#flags #geography #quiz #trivia #countries',text='#quiz #trivia #didyouknow #guess #facts')[b['kind']]
    t=TP.proper(b['title']);cap=dict(title=t[:90],text=f"{t}{'' if t[-1]=='?' else '.'} Eight questions, and {hard} is where most people go quiet.\n\n{ask}\n\n📌 Checked with Wikipedia.\nNew battles every day on Versus Atlas.",tags=tags)
    return dict(title=b['title'],sub='8 QUESTIONS',q=b['q'],kind=b['kind'],emoji=b['em'],cat='quiz',rows=rows,source='Wikipedia',fmt='n',hook=['Can you get all eight?'],cap=cap)
def text(page):
    w=page[:5]=='wikt:';p=page[5:] if w else page;u=f"https://en.{'wiktionary' if w else 'wikipedia'}.org/w/api.php?action=query&format=json&prop=extracts&explaintext=1&redirects=1&titles={urllib.parse.quote(p)}"
    for k in range(4):
        r=subprocess.run(['curl','-sS','-m','40','-A','VersusAtlas/1.0 (https://github.com/ShankarXD/versus-atlas)',u],capture_output=True,text=True).stdout
        try: return next(iter(json.loads(r)['query']['pages'].values())).get('extract','')
        except Exception: time.sleep(3+6*k)
    return ''
if __name__=='__main__' and sys.argv[1:2]==['check']:
    done=ok();only=sys.argv[2:]
    for i,b in bank().items():
        if i in done and not only or only and i not in only: continue
        bad=[]
        assert len(b['rows'])==8,(i,len(b['rows']))
        for x in b['rows']:
            t=text(x['page']);time.sleep(.25)
            if not re.search(x['need'],t,re.I|re.S): bad.append((x['n'],x['a'],x['page'],len(t)))
        print(i,'ok' if not bad else bad,flush=True)
        if bad: done.pop(i,None)
        else: done[i]=time.strftime('%Y-%m-%d')
    json.dump(done,open(OK,'w'),indent=0)
