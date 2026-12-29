"""Famous footballers: every number is read live from Wikipedia when a reel is made, then checked against the last good reading."""
import json,re,os,datetime,itertools,random,urllib.parse
import sources as S
HERE=os.path.dirname(os.path.abspath(__file__))
# key|name on screen|page|flag|shirt|skin 0-5|hair|hair colour|beard|fame 1-10|era (peak decade)|could win the Ballon d'Or|role
P={l.split('|')[0]:l.split('|') for l in '''pele|PELÉ|Pelé|br|10|5|crop|black||10|1960|0|f
maradona|MARADONA|Diego Maradona|ar|10|2|curlymop|black||10|1980|0|f
messi|MESSI|Lionel Messi|ar|10|1|side|brown|full|10|2010|1|f
ronaldo|RONALDO|Cristiano Ronaldo|pt|7|2|quiff|black||10|2010|1|f
r9|R9 RONALDO|Ronaldo (Brazilian footballer)|br|9|3|wedge|black||9.5|2000|1|f
cruyff|CRUYFF|Johan Cruyff|nl|14|0|long70|brown||9|1970|1|f
vanbasten|VAN BASTEN|Marco van Basten|nl|9|0|side|brown||8|1980|1|f
zidane|ZIDANE|Zinedine Zidane|fr|10|1|bald|brown|stubble|9.5|2000|1|m
ronaldinho|RONALDINHO|Ronaldinho|br|10|3|ponytail|black||9.5|2000|1|f
beckenbauer|BECKENBAUER|Franz Beckenbauer|de|5|0|wavy|brown||8|1970|1|d
platini|PLATINI|Michel Platini|fr|10|0|curly|brown||7.5|1980|1|m
eusebio|EUSÉBIO|Eusébio|pt|10|5|crop|black||8|1960|1|f
puskas|PUSKÁS|Ferenc Puskás|hu|10|0|slick|black||8|1950|1|f
distefano|DI STÉFANO|Alfredo Di Stéfano|ar|9|0|receding|brown||7.5|1950|1|f
muller|GERD MÜLLER|Gerd Müller|de|13|0|shaggy|black||8|1970|1|f
garrincha|GARRINCHA|Garrincha|br|7|4|crop|black||7.5|1960|0|f
best|GEORGE BEST|George Best|nir|7|0|long70|black|full|8|1960|1|f
charlton|BOBBY CHARLTON|Bobby Charlton|gb-eng|9|0|receding|blond||7|1960|1|m
baggio|BAGGIO|Roberto Baggio|it|10|1|ponytail|brown|goatee|8.5|1990|1|f
maldini|MALDINI|Paolo Maldini|it|3|1|shoulder|brown|stubble|8.5|1990|1|d
matthaus|MATTHÄUS|Lothar Matthäus|de|10|0|curly|brown||7.5|1990|1|m
gullit|GULLIT|Ruud Gullit|nl|10|4|dreads|black|moustache|8|1980|1|f
rijkaard|RIJKAARD|Frank Rijkaard|nl|17|4|curlymop|black|moustache|7|1980|1|m
romario|ROMÁRIO|Romário|br|11|3|crop|black||8|1990|0|f
rivaldo|RIVALDO|Rivaldo|br|10|3|crop|black|goatee|8|1990|1|f
kaka|KAKÁ|Kaká|br|8|1|side|brown||8.5|2000|1|m
henry|HENRY|Thierry Henry|fr|12|4|bald|black|goatee|9|2000|1|f
shearer|SHEARER|Alan Shearer|gb-eng|9|0|crop|brown||7.5|1990|1|f
cantona|CANTONA|Eric Cantona|fr|7|1|crop|black|stubble|8|1990|1|f
bergkamp|BERGKAMP|Dennis Bergkamp|nl|8|0|crop|blond||8|1990|1|f
batistuta|BATISTUTA|Gabriel Batistuta|ar|9|1|shoulder|blond|stubble|8|1990|1|f
shevchenko|SHEVCHENKO|Andriy Shevchenko|ua|7|0|side|blond||7.5|2000|1|f
raul|RAÚL|Raúl (footballer)|es|7|1|curly|black||8|2000|1|f
figo|FIGO|Luís Figo|pt|7|1|slick|black|stubble|8|2000|1|m
beckham|BECKHAM|David Beckham|gb-eng|7|0|mohawk|blond|stubble|9|2000|1|m
xavi|XAVI|Xavi (footballer, born 1980)/Xavi Hernández/Xavi Hernandez|es|8|1|side|black||8|2010|1|m
iniesta|INIESTA|Andrés Iniesta|es|6|0|bald|brown||8.5|2010|1|m
ibra|IBRAHIMOVIĆ|Zlatan Ibrahimović|se|10|1|bun|black|goatee|9|2010|1|f
lewa|LEWANDOWSKI|Robert Lewandowski|pl|9|0|side|brown|stubble|8.5|2010|1|f
suarez|SUÁREZ|Luis Suárez (footballer, born 1987)/Luis Suárez (Uruguayan footballer)/Luis Alberto Suárez|uy|9|1|side|black|stubble|8.5|2010|1|f
neymar|NEYMAR|Neymar|br|10|2|mohawk|black|goatee|9.5|2010|1|f
mbappe|MBAPPÉ|Kylian Mbappé|fr|10|4|crop|black||9.5|2020|1|f
haaland|HAALAND|Erling Haaland|no|9|0|bun|blond||9|2020|1|f
modric|MODRIĆ|Luka Modrić|hr|10|0|shoulder|blond||8.5|2010|1|m
salah|SALAH|Mohamed Salah|eg|10|3|curlymop|black|full|9|2010|1|f
benzema|BENZEMA|Karim Benzema|fr|19|2|bald|black|full|8.5|2010|1|f
rooney|ROONEY|Wayne Rooney|gb-eng|10|0|crop|brown|stubble|8.5|2010|1|f
drogba|DROGBA|Didier Drogba|ci|11|5|shoulder|black|goatee|8.5|2000|1|f
etoo|ETO'O|Samuel Eto'o|cm|9|5|bald|black||8.5|2000|1|f
weah|WEAH|George Weah|lr|14|5|crop|black||7.5|1990|1|f
robben|ROBBEN|Arjen Robben|nl|11|0|bald|blond||8.5|2010|1|f
lineker|LINEKER|Gary Lineker|gb-eng|10|0|side|black||7|1980|1|f
klose|KLOSE|Miroslav Klose|de|11|0|crop|brown||8|2000|1|f
delpiero|DEL PIERO|Alessandro Del Piero|it|7|1|curly|black|stubble|8|2000|1|f
totti|TOTTI|Francesco Totti|it|10|1|shoulder|blond|stubble|8|2000|1|f
zico|ZICO|Zico (footballer)|br|10|1|curly|blond||7.5|1980|0|m
klinsmann|KLINSMANN|Jürgen Klinsmann|de|18|0|shaggy|blond||7.5|1990|1|f
kane|HARRY KANE|Harry Kane|gb-eng|9|0|side|blond|stubble|8.5|2020|1|f
bale|BALE|Gareth Bale|gb-wls|11|0|bun|brown|stubble|8|2010|1|f
debruyne|DE BRUYNE|Kevin De Bruyne|be|7|0|crop|ginger|stubble|8.5|2010|1|m
hazard|HAZARD|Eden Hazard|be|10|1|crop|black|stubble|8|2010|1|f
aguero|AGÜERO|Sergio Agüero|ar|11|2|mohawk|black|stubble|8|2010|1|f
villa|DAVID VILLA|David Villa|es|7|1|quiff|black|goatee|7.5|2010|1|f
torres|TORRES|Fernando Torres|es|9|0|side|blond||8|2000|1|f
gerrard|GERRARD|Steven Gerrard|gb-eng|4|0|crop|brown||8.5|2000|1|m
lampard|LAMPARD|Frank Lampard|gb-eng|8|0|side|brown||8|2000|1|m
pirlo|PIRLO|Andrea Pirlo|it|21|1|shoulder|brown|full|8.5|2000|1|m
ramos|SERGIO RAMOS|Sergio Ramos|es|15|1|side|brown|full|8.5|2010|1|d'''.split('\n')}
def rev(page):
    for q in page.split('/'):
        w=rev1(q)
        if 'nfobox football biography' in w: return w
    raise ValueError('no footballer page '+page)
def rev1(page):
    d=(datetime.date.today()-datetime.timedelta(days=2)).isoformat()+'T00:00:00Z' # two days old: jokes are gone by then
    r=json.loads(S.get('https://en.wikipedia.org/w/api.php?action=query&prop=revisions&rvlimit=1&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&rvstart='+d+'&titles='+urllib.parse.quote(page),60));return r['query']['pages'][0]['revisions'][0]['slots']['main']['content']
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S);s=re.sub(r'<ref[^>]*/>','',s);s=re.sub(r'<ref.*?</ref>','',s,flags=re.S)
    return s
def flat(s): return re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s)
n=lambda s:(lambda m:int(m[0]) if m else 0)(re.search(r'\d+',re.sub(r'[,(){}\'+]|&nbsp;|<[^>]*>','',flat(s or ''))))
def box(w):
    w=re.sub(r'[ \t]+\|\s*(?=(?:national|total|youth)?_?(?:caps|goals|team|clubs|years)\d*\s*=)','\n| ',w)
    i=w.lower().find('{{infobox football biography');d=0;j=i
    while j<len(w):
        if w[j:j+2]=='{{': d+=1;j+=2;continue
        if w[j:j+2]=='}}':
            d-=1;j+=2
            if not d: break
            continue
        j+=1
    return {m[1].strip().lower().replace('_',''):m[2].strip() for m in re.finditer(r'^\s*\|\s*([\w]+)\s*=[ \t]*(.*)$',re.sub(r'\n(?!\s*\|)',' ',w[i:j]).replace(' | caps',"\n| caps").replace(' | goals',"\n| goals").replace('| goals','\n| goals').replace('| caps','\n| caps').replace('| nationalgoals','\n| nationalgoals').replace('| nationalcaps','\n| nationalcaps').replace('| nationalteam','\n| nationalteam'),flags=re.M)}
def span(s):
    """how many titles a line of years holds: 1958, 1962, 1970 -> 3; 2005-06, 2008-09 -> 2"""
    s=re.sub(r'\{\{[^{}]*\}\}','',flat(s));s=re.sub(r'\((?:shared|record|with)[^)]*\)','',s,flags=re.I);return len(re.findall(r'(?<![\d–/-])(?:19|20)\d\d(?:\s*[–/-]\s*(?:\d{4}|\d\d))?',s))
WC=r'^(FIFA )?World Cup$';UC=r'^(UEFA )?(Champions League|European Cup)(\s*/\s*(UEFA )?(Champions League|European Cup))?$';CO=r'^(UEFA )?(European Championship|Euro\b)|^Copa Am[eé]rica|^South American Championship|^(CAF )?Africa(n)? Cup of Nations|^African Cup'
LG=r'^(La Liga|Primera Divisi[oó]n|Primera División|Serie A|Bundesliga|Premier League|Football League First Division|First Division|Ligue 1|French Division 1|Division 1|Eredivisie|Primeira Liga|Primeira Divisão|Belgian (First|Pro)|Nemzeti|Hungarian|Allsvenskan|Ekstraklasa|Ukrainian|Vyshcha Liha|Süper Lig|Austrian|Swiss Super|Egyptian|Scottish Premier|Campeonato Brasileiro Série A|Campeonato Brasileiro$|Taça Brasil|Torneio Roberto Gomes|Argentine Primera|Major League|MLS Cup|NASL|North American Soccer|Colombian|Categoría Primera A|Saudi Pro|Croatian|Prva HNL|Bosnian|Liga I|Greek|Super League Greece|Alpha Ethniki|A Group|Parva|Bulgarian|Uzbek|Uruguayan Primera|J1 League|Russian Premier|Bundesliga \(Austria\)|Chilean)'
def honours(w):
    i=[m.start() for m in re.finditer(r'^==+\s*(?:Honou?rs.*|Career honou?rs.*|Titles.*)==+\s*$',w,flags=re.M)]
    if not i: return {}
    t=w[i[0]:];m=re.search(r'\n==[^=].*?==\s*\n',t[5:]);t=t[:m.start()+5] if m else t;o=dict(wc=0,uc=0,co=0,lg=0,bo=0);L=[];solo=False;kid=False;TR_=[]
    for l in t.split('\n'):
        if not l.startswith('*'):
            if re.match(r"\s*(?:'''|=+|;)\s*(?:Individual|Personal|Records|Manager|Coach|As (?:a )?(?:manager|coach)|Head coach|Assistant|Executive|President|Orders|Performance)",l,re.I): solo=True
            if re.match(r"\s*(?:'''|=+|;)",l): kid=bool(re.search(r'U-?\s?\d\d|under|youth|olympic|\bB\b',flat(l),re.I))
            continue
        s=flat(re.sub(r"'''?|\{\{(?:nowrap|small)\|",'',l.lstrip('* '))).strip()
        if re.search(r'runner|third|fourth|4th|3rd|semi|conference|second place|silver|bronze|finalist|under-|U-?\d\d|youth|olympic',s.split(':')[0],re.I): continue
        k,_,v=s.partition(':');k=re.sub(r'\s*\(.*?\)|\{\{.*?\}\}','',k).strip();c=span(re.split(r';|runner[- ]?up|runners|fourth|third|bronze|silver|semi',v,flags=re.I)[0])
        if not c: continue
        L.append((k,c))
        for q,r in(('wc',WC),('uc',UC),('co',CO),('lg',LG)):
            if not solo and not(kid and q in('wc','co')) and re.search(r,k) and not re.search(r'beach|futsal',k,re.I) and not(q=='lg' and re.search(r'cup|trophy',k,re.I) and not re.match('MLS Cup',k)): o[q]+=c;TR_.append((q,k,c))
        if solo and re.match(r"(FIFA )?Ballon d'Or$",k.replace('’',"'")): o['bo']+=c
    o['_']=L;o['_t']=[(q,k,c0) for q,k,c0 in TR_];return o
def read(key):
    p=P[key];w=clean(rev(p[2]));b=box(w);cl=[(n(b.get(f'caps{i}')),n(b.get(f'goals{i}'))) for i in range(1,40) if f'goals{i}' in b or f'caps{i}' in b]
    ca,cg=n(b.get('totalcaps')),n(b.get('totalgoals'));sa,sg=sum(x[0] for x in cl),sum(x[1] for x in cl)
    if not ca: ca,cg=sa,sg
    N=[(flat(b.get(f'nationalteam{i}','')),n(b.get(f'nationalcaps{i}')),n(b.get(f'nationalgoals{i}'))) for i in range(1,14)]
    N=[x for x in N if x[0] and not re.search(r'U-?\d\d|under|\bB\b|olympic|youth|XI|amateur|Catalonia|Basque|League|Colombia\b|Schoolboy|Guanabara|Paulista|Andalusia|Castile|Asturias|beach|futsal|\b\d\d$|Madrid|Rio de Janeiro|São Paulo',x[0],re.I)]
    h=honours(w);return dict(ca=ca,cg=cg,ic=sum(x[1] for x in N),ig=sum(x[2] for x in N),nat=[x[0] for x in N],sum=(sa,sg),**h)
# ---------- the numbers a reel may use
SNAP=os.path.join(HERE,'legends.json')
def tables():
    """Ballon d'Or wins and World Cup goals, from the two lists that keep count of them"""
    import wikitable as WT
    bo={};wg={}
    for t in WT.tables("Ballon d'Or"):
        if t['head'][:2]==['Player','Winner']:
            for r in t['rows']: bo[re.sub(r'\s*\(.*|[†‡*]','',r[0]).strip()]=n(r[1].split('(')[0])
    for t in WT.tables('List of FIFA World Cup top goalscorers'):
        if t['head'][:4]==['Rank','Player','Team','Goals scored'] and len(t['rows'])>80:
            for r in t['rows']: wg[re.sub(r'\s*\(.*|[†‡*♦]','',r[1]).strip()]=n(r[3])
    if len(bo)<20 or len(wg)<80: raise ValueError('lists not readable')
    return bo,wg
def snap(): return json.load(open(SNAP)) if os.path.exists(SNAP) else {}
SKIP={'etoo':('uc','big'),'rivaldo':('lg','big')} # counts people argue about are left out
KEYS=('ca','cg','ic','ig','wc','uc','co','lg','bo','wcg')
def stats(key,T=None,keep=True):
    """live numbers; anything that fell, jumped or vanished since the last good reading is not believed"""
    old=snap().get(key);p=P[key]
    try:
        r=read(key);T=T or tables();nm=re.sub(r'\s*\(.*','',p[2].split('/')[0]);r['bo']=0 if key=='suarez' else T[0].get(nm,0);r['wcg']=T[1].get(nm)
        if abs(r['sum'][1]-r['cg'])>.02*max(1,r['cg']) or abs(r['sum'][0]-r['ca'])>.02*max(1,r['ca']): r['ca']=r['cg']=None # the page does not agree with itself
        q={k:r.get(k) for k in KEYS}
        if old and keep:
            for k in KEYS:
                a,b=old.get(k),q[k]
                if a is not None and (b is None or b<a or b>a+(45 if k in('ca','cg','ic','ig') else 2 if k!='wcg' else 9)): q[k]=a
                if a is None: q[k]=None
    except Exception as e:
        if not old: raise
        print('player from the saved reading:',key,repr(e)[:80],flush=True);q=dict(old)
    q['ag']=q['cg']+q['ig'] if q['cg'] is not None else None;q['gpg']=round(q['ag']/(q['ca']+q['ic']),2) if q['ag'] is not None and q['ca']+q['ic']>150 else None;q['big']=q['wc']+q['co']+q['uc']+q['lg']
    if p[11]=='0': q['bo']=None
    for s in SKIP.get(key,()): q[s]=None
    if q['wcg'] is None and key in('zidane',): q['wcg']=5
    return q
# name on screen, format, weight, how it is said in a caption
ST=dict(wc=('WORLD CUPS WON','n',3),bo=("BALLON D'OR WINS",'n',3),ag=('LEAGUE + COUNTRY GOALS','n',2.6),wcg=('WORLD CUP GOALS','n',2.6),ig=('GOALS FOR COUNTRY','n',2.2),uc=('CHAMPIONS LEAGUES','n',2.2),gpg=('GOALS PER GAME','r',2.2),cg=('LEAGUE GOALS','n',1.8),big=('BIG TROPHIES','n',1.8),lg=('LEAGUE TITLES','n',1.2),ic=('GAMES FOR COUNTRY','n',1.2))
# the same records as a question anybody understands, the small print, what the tower is made of, and the word under the number
ASK=dict(wc=('WHO WON MORE WORLD CUPS?','','cup','WORLD CUPS'),bo=("WHO WON MORE BALLON D'ORS?",'THE BEST PLAYER IN THE WORLD AWARD','gold',"BALLON D'ORS"),ag=('WHO SCORED MORE GOALS?','LEAGUE + COUNTRY GOALS','ball','GOALS'),wcg=('WHO SCORED MORE AT WORLD CUPS?','GOALS AT WORLD CUPS','ball','GOALS'),ig=('WHO SCORED MORE FOR HIS COUNTRY?','GOALS FOR THE NATIONAL TEAM','ball','GOALS'),uc=('WHO WON MORE CHAMPIONS LEAGUES?',"EUROPE'S TOP CLUB PRIZE",'silver','TITLES'),gpg=('WHO SCORES MORE PER GAME?','LEAGUE + COUNTRY GAMES','ball','PER GAME'),cg=('WHO SCORED MORE LEAGUE GOALS?','DOMESTIC LEAGUES','ball','GOALS'),big=('WHO WON MORE BIG TROPHIES?','WORLD + CONTINENT + CHAMPIONS LEAGUE + LEAGUE','cup','TROPHIES'),lg=('WHO WON MORE LEAGUE TITLES?','','silver','TITLES'),ic=('WHO PLAYED MORE FOR HIS COUNTRY?','GAMES FOR THE NATIONAL TEAM','block','GAMES'))
SAME=[{'cg','ag'},{'cg','gpg'},{'lg','big'},{'ig','ag'}]
card=lambda k:(lambda p:dict(n=p[1],cc=p[3],no=p[4],sk=int(p[5]),hair=p[6],hc=p[7],beard=p[8]))(P[k])
fame=lambda k:float(P[k][9])
def race(keys,D,seed):
    """three tests, the lowest number leaves each time. Never a tie for last place."""
    R=random.Random(seed*13+5);best=None
    for tr in itertools.permutations(ST,3):
        if any(len(s&set(tr))>1 for s in SAME[:3]): continue
        L=list(keys);out=[];sc=ST[tr[2]][2]*1.1+sum(ST[t][2] for t in tr[:2])*.5
        for t in tr:
            v=[D[k][t] for k in L]
            if None in v: break
            o=sorted(v)
            if o[0]==o[1] or t=='gpg' and o[1]-o[0]<.02: break
            x=L[v.index(o[0])];L.remove(x);out.append(x);sc+=min(1,o[0]/max(1e-9,o[1]))*.9
        if len(out)<3: continue
        fav=max(keys,key=fame);sc+=0 if out[0]==fav else 1.6;sc+=.5*(out[1]!=fav);sc+=R.random()*2.4
        if best is None or sc>best[0]: best=(sc,tr,out,L[0])
    return best
def duel(a,b,D,seed):
    """five rounds. Whoever leads on more of all the records wins, and the loser keeps the best two of his own"""
    R=random.Random(seed*17+3);V=[t for t in ST if D[a][t] is not None and D[b][t] is not None and D[a][t]!=D[b][t] and not(t=='gpg' and abs(D[a][t]-D[b][t])<.02)]
    A=[t for t in V if D[a][t]>D[b][t]];Z=[t for t in V if t not in A];w=lambda L:sum(ST[t][2] for t in L)
    if not A or not Z: return None
    win,los=(A,Z) if (len(A),w(A))>=(len(Z),w(Z)) else (Z,A);rk=lambda L:sorted(L,key=lambda t:-ST[t][2]-R.random()*1.2)
    def pick(L,m):
        o=[]
        for t in rk(L):
            if len(o)<m and not any(len(s&set(o+[t]))>1 for s in SAME[:3]): o.append(t)
        return o
    l=pick(los,2);m=5-len(l);u=pick(win,m)
    if len(u)<m: u+= [t for t in rk(win) if t not in u][:m-len(u)]
    if len(u)<m or len(l)<1: return None
    last=max(u,key=lambda t:ST[t][2]);u.remove(last);o=[]
    seqs=[[l[0],u[0],l[1],u[1]],[u[0],l[0],u[1],l[1]],[l[0],l[1],u[0],u[1]],[l[0],u[0],u[1],l[1]]] if len(l)==2 else [[l[0],*u],[u[0],l[0],*u[1:]]]
    return R.choice(seqs)+[last]
KIND={'gr','so'}
mon=lambda:f"{datetime.date.today():%b %Y}"
sayn=lambda k:' '.join(w.capitalize() if not w[1:2].isdigit() else w for w in P[k][1].split()).replace("O'","O'").replace('De ','De ')
V=lambda v,t:f'{v:.2f}' if ST[t][1]=='r' else f'{v:,}'
NOTE='League goals count domestic leagues only.'
lab0=lambda s:ST[s][0].capitalize().replace('Champions leagues','Champions Leagues').replace('World cup','World Cup').replace("Ballon d'or","Ballon d'Or").replace('cups won','Cups won')
def gr(sp,sd,T0):
    T=None
    try: T=tables()
    except Exception as e: print('lists',repr(e)[:80])
    D={k:stats(k,T) for k in sp['p']} if T else {k:finish(k) for k in sp['p']}
    b=race(sp['p'],D,sd)
    if not b: return None
    _,tr,out,win=b;K=list(sp['p']);random.Random(sd).shuffle(K);R=random.Random(sd*7);W=P[win][1];r0=lambda k:K.index(k)
    t=dict(title='THE GOAT RACE',sub='4 LEGENDS, 3 TESTS, 1 CROWN',cat='legends',pl=[card(k) for k in K],rounds=[dict(t=ST[s][0],fmt=ST[s][1],v=[D[k][s] for k in K]) for s in tr],out=[r0(k) for k in out],win=r0(win),items=[dict(n=P[k][1],cc=P[k][3],no=P[k][4],card='kit',v=[4-i]) for i,k in enumerate([win]+out[::-1])],source='Wikipedia, '+mon(),fmt='n')
    f0=max(K,key=fame);t['hook']=list(R.choice([('4 LEGENDS','1 CROWN'),('ONLY ONE','GETS PAST THE GOAT'),('WHO GETS','THE HORNS FIRST?'),('THE KING GOAT','IS NOT IMPRESSED')]+([('IS THIS HOW',f'{P[f0][1]} GOES OUT?')] if win!=f0 else [('CAN ANYONE',f'STOP {P[f0][1]}?')])))
    t['ask']=list(R.choice([(f'WHO STOPS {W}','TOMORROW?'),('WHO WENT OUT','TOO EARLY?'),('WHO DESERVED','THE CROWN?'),('WHICH LEGEND','IS MISSING?')]))
    names=[sayn(k) for k in K];lines='\n'.join(f"Test {i+1}: {lab0(s)}" for i,s in enumerate(tr))
    tg=['#football','#goat',*['#'+re.sub(r'\W','',sayn(k)) for k in sorted(K,key=lambda k:-fame(k))[:2]],'#soccer','#footballlegends']
    ask=R.choice(['Who should face the goat tomorrow?','Which legend went out too early?','Is this the right winner? Tell us why.','Which four legends should race next?'])
    t['cap']=dict(text=f"{', '.join(names[:3])} and {names[3]}. Three tests. The lowest number gets the horns. 🐏\n\n{lines}\n\nThree get launched. One gets the crown. {ask}\n\n📌 Source: Wikipedia, {mon()}. {NOTE if {'cg','ag','gpg'}&set(tr) else ''}\nA new race every day on Versus Atlas.".replace('.  \n','.\n').replace('. \n','.\n'),tags=' '.join(tg),title=f"The GOAT race: {', '.join(names)}"[:90]);return t
def finish(k):
    q=dict(snap()[k]);p=P[k];q['ag']=q['cg']+q['ig'] if q['cg'] is not None else None;q['gpg']=round(q['ag']/(q['ca']+q['ic']),2) if q['ag'] is not None and q['ca']+q['ic']>150 else None;q['big']=q['wc']+q['co']+q['uc']+q['lg']
    if p[11]=='0': q['bo']=None
    for s in SKIP.get(k,()): q[s]=None
    return q
def so(sp,sd,T0):
    T=None
    try: T=tables()
    except Exception as e: print('lists',repr(e)[:80])
    K=[sp['a'],sp['b']];D={k:stats(k,T) if T else finish(k) for k in K};o=duel(*K,D,sd)
    if not o: return None
    R=random.Random(sd*7);a,b=K;rd=[dict(t=ST[s][0],fmt=ST[s][1],a=D[a][s],b=D[b][s],q=ASK[s][0],sub=ASK[s][1],item=ASK[s][2],u=ASK[s][3]) for s in o];sa=sum(x['a']>x['b'] for x in rd);win,los=(a,b) if sa>2 else (b,a);W=P[win][1];A,Z=sayn(a),sayn(b)
    t=dict(title=f'{P[a][1]} VS {P[b][1]}',sub='WHO IS BETTER?',cat='legends',pl=[card(a),card(b)],vs=[dict(n=P[k][1],cc=P[k][3],no=P[k][4],card='kit') for k in K],rounds=rd,items=[],source='Wikipedia, '+mon(),fixed=1)
    t['hook']=['WHO IS BETTER?','5 ROUNDS, 1 WINNER']
    t['ask']=list(R.choice([('WHICH STAT','DID WE FORGET?'),(f'WHO SHOULD {W}','FACE NEXT?'),('DO YOU','AGREE?'),(f'IS {W}','REALLY BETTER?')]))
    lab=lab0
    ask=R.choice(['Which stat did we forget?','Is that a fair result?','Who should the winner face next?','Do you agree?'])
    t['cap']=dict(text=f"{A} or {Z}: who is better? Five rounds. The bigger number wins the round. ⚽\n\n"+'\n'.join(f"Round {i+1}: {lab(s)}" for i,s in enumerate(o))+f"\n\nWho did you pick? {ask}\n\n📌 Source: Wikipedia, {mon()}. {NOTE if {'cg','ag','gpg'}&set(o) else ''}".rstrip()+"\nTwo legends, side by side, every day on Versus Atlas.",tags=' '.join(['#football','#'+re.sub(r'\W','',A),'#'+re.sub(r'\W','',Z),'#soccer','#goat','#footballstats']),title=f'{A} vs {Z}: who is better?'[:90]);return t
GO=dict(gr=gr,so=so)
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['save']: # take a fresh reading of everyone
        T=tables();o={}
        for k in P:
            SKIP.clear();q=stats(k,T,keep=False);o[k]={x:q[x] for x in KEYS}
            if P[k][11]=='0': o[k]['bo']=None
            print(k,o[k],flush=True)
        json.dump(o,open(SNAP,'w'),indent=0)
