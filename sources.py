"""Live data only: every number is fetched from its public source when a reel is made (cached for that run)."""
import csv,hashlib,io,json,os,subprocess,time,urllib.parse,zipfile,functools
C=os.environ.get('VA_CACHE','.cache');os.makedirs(C,exist_ok=True)
UA='VersusAtlas/1.0 (data comparison videos; github.com/ShankarXD)'
PACE=[0]
def wiki(u,t):
    """Wikipedia's rules: say who you are, go slowly, and wait as long as it asks"""
    for k in range(6):
        time.sleep(max(0,PACE[0]-time.time()));PACE[0]=time.time()+.7
        r=subprocess.run(['curl','-sSgL','--compressed','-m',str(t),'-A','VersusAtlas/1.0 (https://github.com/ShankarXD/versus-atlas; data videos)','-D','-','-o',C+f'/_w{os.getpid()}',u],capture_output=True,text=True,errors='replace');code=[l.split()[1] for l in r.stdout.splitlines() if l.startswith('HTTP/')][-1:]
        if code==['200']: return open(C+f'/_w{os.getpid()}','rb').read()
        if code==['404']: break
        w=[l.split(':')[1].strip() for l in r.stdout.splitlines() if l.lower().startswith('retry-after')];time.sleep(min(70,int(w[-1])+1 if w and w[-1].isdigit() else 10+10*k))
    raise RuntimeError(f'source down: {u[:90]} {code}')
def get(u,t=120,tries=3):
    f=f'{C}/{hashlib.md5(u.encode()).hexdigest()}'
    if os.path.exists(f) and time.time()-os.path.getmtime(f)<86400*float(os.environ.get('VA_CACHE_DAYS','1')): return open(f,'rb').read()
    if 'wikimedia.org' in u or 'wikipedia.org' in u: b=wiki(u,t);open(f,'wb').write(b);return b
    for k in range(tries):
        r=subprocess.run(['curl','-sSgL','--compressed','--fail','-m',str(t),'-A',UA,u],capture_output=True)
        if r.returncode==0 and r.stdout: open(f,'wb').write(r.stdout); return r.stdout
        time.sleep(2+5*k)
    raise RuntimeError(f'source down: {u[:90]} {r.stderr[:80]}')
memo=functools.lru_cache(maxsize=None)
CODES=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'node_modules/i18n-iso-countries/codes.json')))
I3={c[1]:(c[0].lower(),c[2]) for c in CODES};NUM={c[0].lower():c[2] for c in CODES}
@functools.lru_cache()
def countries():
    o={}
    for r in json.loads(get('https://api.worldbank.org/v2/country?format=json&per_page=400'))[1]:
        if r['region']['id']!='NA' and r['id'] in I3: o[r['id']]=dict(n=r['name'],cc=I3[r['id']][0],r=r['region']['id'])
    return o
@memo
def wb(ind):
    j=json.loads(get(f'https://api.worldbank.org/v2/country/all/indicator/{ind}?format=json&per_page=25000&date=1960:2030',180))
    o={}
    for r in j[1]:
        if r['value'] is not None and r['countryiso3code']: o.setdefault(r['countryiso3code'],{})[int(r['date'])]=float(r['value'])
    return o
@memo
def owid(url,col):
    o={}
    for r in table(url):
        iso=r.get('iso_code') or r.get('code') or r.get('Code') or '';y=r.get('year') or r.get('Year');c=col
        if not c: c=[k for k in r if k.lower() not in('entity','code','year','time')][0]
        if len(iso)==3 and r.get(c) not in(None,''):
            try:o.setdefault(iso,{})[int(y)]=float(r[c])
            except ValueError: pass
    return o
GH='https://raw.githubusercontent.com/'
@memo
def table(url,delim=','): return list(csv.DictReader(io.StringIO(get(url,240).decode('utf-8','replace')),delimiter=delim))
football=lambda:table(GH+'martj42/international_results/master/results.csv')
olympics=lambda:table(GH+'rgriff23/Olympic_history/master/data/athlete_events.csv')
RTB=GH+'komed3/rtb-api/main/api/'
@functools.lru_cache()
def rich():
    """today's list. The file called latest can be months old, so the newest dated one is used, and never one older than ten days"""
    import datetime
    d=datetime.date.today()
    try: d=min(d,datetime.date.fromisoformat(get(RTB+'latest').decode().strip()[:10]))
    except Exception: pass
    for k in range(11):
        r=subprocess.run(['curl','-sSgL','--compressed','--fail','-m','60','-A',UA,RTB+f'list/rtb/{d-datetime.timedelta(days=k)}'],capture_output=True)
        if r.returncode==0 and r.stdout:
            J=json.loads(r.stdout)
            if J.get('list'): return J
    raise RuntimeError('source down: no recent rich list')
def rich_hist(u):
    o={}
    for l in get(RTB+f'profile/{u}/history').decode().splitlines():
        p=l.split()
        if len(p)>=3 and p[1].isdigit(): o[p[0]]=(int(p[1]),float(p[2]),float(p[3]) if len(p)>3 else 0)
    return o
def rich_info(u): return json.loads(get(RTB+f'profile/{u}/info'))
@functools.lru_cache()
def animals():
    z=zipfile.ZipFile(io.BytesIO(get('https://genomics.senescence.info/species/dataset.zip')))
    n=[x for x in z.namelist() if x.endswith('data.txt')][0]
    return list(csv.DictReader(io.StringIO(z.read(n).decode('utf-8','replace')),delimiter='\t'))
@functools.lru_cache()
def cities():
    z=zipfile.ZipFile(io.BytesIO(get('https://download.geonames.org/export/dump/cities15000.zip')))
    return [l.split('\t') for l in z.read('cities15000.txt').decode('utf-8').splitlines()]
def wikidata(q):
    d=json.loads(get('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(q),int(os.environ.get('VA_WD_T','70')),int(os.environ.get('VA_WD_N','2'))))
    return [{k:v['value'] for k,v in r.items()} for r in d['results']['bindings']]
