"""Topics people are talking about now: pay by job, records from Wikipedia lists, what the world looked up this week, what $1,000 became. All read live."""
import json,re,os,datetime,collections,urllib.parse,csv,io
import sources as S, wikitable as WT
DAY=None # the result card is drawn hours after its reel; this keeps it on the same week
HERE=os.path.dirname(os.path.abspath(__file__))
# ---------- jobs: US Bureau of Labor Statistics, wages for every job
JOBS={l.split('|')[1]:(l.split('|')[0],l.split('|')[2],l.split('|')[3]) for l in '''291242|ORTHOPEDIC SURGEON|1f9b4|h
291212|HEART DOCTOR|1fac0|h
291224|RADIOLOGIST|1fa7b|h
291211|ANESTHESIOLOGIST|1f489|h
291213|SKIN DOCTOR|1f9f4|h
291241|EYE SURGEON|1f441|h
291217|NEUROLOGIST|1f9e0|h
291223|PSYCHIATRIST|1f6cb|h
291221|CHILDREN'S DOCTOR|1f9f8|h
291215|FAMILY DOCTOR|1fa7a|h
291214|EMERGENCY DOCTOR|1f691|h
291243|CHILDREN'S SURGEON|1f9d2|h
291249|SURGEON (ALL OTHERS)|1fa79|h
291218|BIRTH DOCTOR|1f476|h
291222|LAB DOCTOR|1f52c|h
291216|HOSPITAL DOCTOR|1f3e5|h
291024|FALSE TEETH DENTIST|1f9b7|h
291229|SPECIALIST DOCTOR|1f9ec|h
291022|ORAL SURGEON|1f9b7|h
291023|ORTHODONTIST|1f601|h
291021|DENTIST|1f9b7|h
291151|NURSE ANESTHETIST|1f637|h
291171|NURSE PRACTITIONER|1f469-200d-2695-fe0f|h
291141|NURSE|1f469-200d-2695-fe0f|h
291051|PHARMACIST|1f48a|h
291131|VET|1f436|h
291123|PHYSIOTHERAPIST|1f9d1-200d-1f9bd|h
532011|PILOT|1f468-200d-2708-fe0f|v
532021|AIR TRAFFIC CONTROLLER|1f5fc|v
532031|FLIGHT ATTENDANT|1f9f3|v
533032|TRUCK DRIVER|1f69a|v
533033|DELIVERY DRIVER|1f4e6|v
111011|CEO|1f454|b
113031|FINANCE MANAGER|1f4bc|b
113021|IT MANAGER|1f5a5|t
112021|MARKETING MANAGER|1f4e3|b
112022|SALES MANAGER|1f91d|b
113111|PAY AND BENEFITS MANAGER|1f4b3|b
119041|ENGINEERING MANAGER|1f3d7-fe0f|b
119121|SCIENCE MANAGER|1f9eb|b
231011|LAWYER|2696-fe0f|b
231023|JUDGE|1f9d1-200d-2696-fe0f|b
132011|ACCOUNTANT|1f9ee|b
132051|FINANCE ANALYST|1f4c8|b
193011|ECONOMIST|1f4ca|b
419022|REAL ESTATE AGENT|1f3e0|b
151252|SOFTWARE DEVELOPER|1f468-200d-1f4bb|t
151212|CYBERSECURITY ANALYST|1f510|t
152051|DATA SCIENTIST|1f4ca|t
151221|COMPUTER SCIENTIST|1f9ee|t
151254|WEB DEVELOPER|1f310|t
151255|WEB DESIGNER|1f3a8|t
151232|IT SUPPORT|1f3a7|t
151244|NETWORK ADMIN|1f5a7|t
151241|NETWORK ARCHITECT|1f4e1|t
151242|DATABASE ADMIN|1f5c4|t
151243|DATABASE ARCHITECT|1f5c3|t
172061|CHIP ENGINEER|1f4be|e
172171|OIL ENGINEER|1f6e2|e
172011|ROCKET ENGINEER|1f680|e
172041|CHEMICAL ENGINEER|1f9ea|e
172161|NUCLEAR ENGINEER|2622-fe0f|e
172071|ELECTRICAL ENGINEER|1f50c|e
172141|MECHANICAL ENGINEER|2699-fe0f|e
172051|CIVIL ENGINEER|1f309|e
171011|ARCHITECT|1f4d0|e
192012|PHYSICIST|269b-fe0f|s
192011|ASTRONOMER|1f52d|s
192021|WEATHER SCIENTIST|26c8-fe0f|s
191042|MEDICAL SCIENTIST|1f52c|s
252021|ELEMENTARY TEACHER|1f34e|p
252031|HIGH SCHOOL TEACHER|1f468-200d-1f3eb|p
333051|POLICE OFFICER|1f46e|p
333021|DETECTIVE|1f575-fe0f|p
332011|FIREFIGHTER|1f468-200d-1f692|p
339092|LIFEGUARD|1f6df|p
211021|SOCIAL WORKER|1f91d|p
399011|CHILDCARE WORKER|1f37c|p
474021|ELEVATOR INSTALLER|1f6d7|r
499051|POWER LINE WORKER|26a1|r
472111|ELECTRICIAN|1f4a1|r
472152|PLUMBER|1f6bf|r
472031|CARPENTER|1fa9a|r
514121|WELDER|1f525|r
493023|CAR MECHANIC|1f527|r
493011|AIRCRAFT MECHANIC|1f6e9-fe0f|r
472061|BUILDER|1f477|r
472181|ROOFER|1f3da-fe0f|r
532022|AIRFIELD WORKER|1f6eb|v
351011|HEAD CHEF|1f468-200d-1f373|f
352014|COOK|1f373|f
353031|WAITER|1f37d-fe0f|f
353011|BARTENDER|1f378|f
353023|FAST FOOD WORKER|1f35f|f
412011|CASHIER|1f6d2|f
412031|SHOP WORKER|1f6cd-fe0f|f
434051|CALL CENTER WORKER|260e-fe0f|f
395012|HAIRDRESSER|1f487|c
271024|GRAPHIC DESIGNER|1f58c-fe0f|c
274021|PHOTOGRAPHER|1f4f7|c
273023|JOURNALIST|1f4f0|c
272022|SPORTS COACH|1f4cb|c
272021|PRO ATHLETE|1f3c6|c
272012|FILM DIRECTOR|1f3ac|c
274032|FILM EDITOR|1f39e-fe0f|c
372011|CLEANER|1f9f9|f
373011|GARDENER|1f33f|f
452092|FARM WORKER|1f33e|f'''.split('\n')}
CODE={'WORKERS':'01','MEAN':'04','LOW':'11','MID':'13','TOP':'15'}
def snap():
    p=os.path.join(HERE,'jobs.json');return json.load(open(p)) if os.path.exists(p) else {}
def bls(ids):
    b=json.dumps(dict(seriesid=ids));f=S.C+'/bls'+__import__('hashlib').md5(b.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    r=json.loads(S.subprocess.run(['curl','-sS','-m','60','-H','Content-Type: application/json','-d',b,'https://api.bls.gov/publicAPI/v1/timeseries/data/'],capture_output=True).stdout)
    if r.get('status')!='REQUEST_SUCCEEDED': raise RuntimeError('BLS '+str(r.get('message'))[:120])
    o={}
    for s in r['Results']['series']:
        v=[(int(x['year']),float(x['value'])) for x in s['data'] if re.fullmatch(r'[\d.]+',x['value'])]
        if v: o[s['seriesID'][17:23]+s['seriesID'][23:]]=max(v)
    json.dump(o,open(f,'w'));return o
def pay(names,what):
    """{name:{MEAN:..}} live from the bureau; its yearly table, kept beside the engine, steps in when the free daily limit is used up"""
    ids=['OEUN0000000000000'+JOBS[n][0]+CODE[w] for n in names for w in what];o={}
    try:
        for i in range(0,len(ids),25): o|={k:v for k,v in bls(ids[i:i+25]).items()}
    except Exception as e: print('pay: using the saved table,',str(e)[:90]);o={}
    K=snap();R={};Y=0
    for n in names:
        q={}
        for w in what:
            v=o.get(JOBS[n][0]+CODE[w]) or K.get(JOBS[n][0]+CODE[w])
            if v: q[w]=v[1];Y=max(Y,v[0])
        R[n]=q
    return R,Y
KIND={'ALL':None,'NODOC':'!h','TRADE':'r','TECH':'t','HEALTH':'h','ENG':'e','CREATIVE':'c','CITY':'p','AIR':'v','SERVICE':'f','OFFICE':'b'}
JB=[l.split('|') for l in '''pay1|HIGHEST-PAID JOBS|IN THE USA, PER YEAR|ALL|MEAN|$
pay2|HIGHEST-PAID JOBS (NO DOCTORS)|IN THE USA, PER YEAR|NODOC|MEAN|$
trade|WHAT TRADES PAY, NO DEGREE NEEDED|IN THE USA, PER YEAR|TRADE|MEAN|$
tech|HIGHEST-PAID TECH JOBS|IN THE USA, PER YEAR|TECH|MEAN|$
eng|WHAT ENGINEERS EARN|IN THE USA, PER YEAR|ENG|MEAN|$
art|WHAT CREATIVE JOBS EARN|IN THE USA, PER YEAR|CREATIVE|MEAN|$
top|JOBS WHERE THE TOP 10% EARN MOST|IN THE USA, NOT DOCTORS|NODOC|TOP|$
low|JOBS WHERE EVEN THE LOWEST PAID EARN WELL|LOWEST 10% OF PAY, USA|ALL|LOW|$
many|HOW MANY PEOPLE DO THESE JOBS|WORKERS IN THE USA|SERVICE|WORKERS|n WORKERS
hero|WHAT EVERYDAY HEROES EARN|IN THE USA, PER YEAR|CITY|MEAN|$
serv|WHAT SERVICE WORKERS EARN|IN THE USA, PER YEAR|SERVICE|MEAN|$'''.split('\n')]
JV='PILOT/DENTIST SOFTWARE DEVELOPER/LAWYER NURSE/HIGH SCHOOL TEACHER ELECTRICIAN/ACCOUNTANT PLUMBER/WEB DESIGNER POLICE OFFICER/FIREFIGHTER HEART DOCTOR/CEO AIR TRAFFIC CONTROLLER/PILOT DATA SCIENTIST/CYBERSECURITY ANALYST ROCKET ENGINEER/PHYSICIST TRUCK DRIVER/ELEMENTARY TEACHER HEAD CHEF/WELDER VET/PHARMACIST ARCHITECT/CIVIL ENGINEER CEO/PRO ATHLETE FLIGHT ATTENDANT/NURSE ELEVATOR INSTALLER/SOFTWARE DEVELOPER JOURNALIST/PHOTOGRAPHER JUDGE/LAWYER FAMILY DOCTOR/DENTIST REAL ESTATE AGENT/CAR MECHANIC FILM DIRECTOR/PRO ATHLETE NUCLEAR ENGINEER/OIL ENGINEER CARPENTER/GRAPHIC DESIGNER BARTENDER/WAITER POWER LINE WORKER/HIGH SCHOOL TEACHER DETECTIVE/ACCOUNTANT RADIOLOGIST/IT MANAGER ASTRONOMER/WEATHER SCIENTIST CASHIER/FAST FOOD WORKER HAIRDRESSER/BARTENDER COMPUTER SCIENTIST/PILOT PSYCHIATRIST/LAWYER AIRCRAFT MECHANIC/PLUMBER NURSE/ELECTRICIAN SOCIAL WORKER/POLICE OFFICER'
JV=[tuple(x.strip() for x in m.split('/')) for m in re.findall(r"(?:^| )((?:[A-Z']+ ?)+/(?:[A-Z']+ ?)+?)(?= (?:"+'|'.join(sorted({re.escape(n) for n in JOBS},key=len,reverse=True))+")/|$)",JV)]
# ---------- records from Wikipedia lists: id|title|sub|page|words in the table head|name column|value column|times|format|category|emoji|look|country column
WL=[l.split('|') for l in '''film|BIGGEST MOVIES OF ALL TIME|WORLDWIDE TICKET SALES|List of highest-grossing films|Peak.*Worldwide gross|Title|Worldwide gross|1|$|film|1f3ac|tile|
filmadj|BIGGEST MOVIES EVER|IN TODAY'S MONEY|List of highest-grossing films|Worldwide gross \\(20|Title|Worldwide gross|1|$|film|1f39f-fe0f|tile|
filmcost|MOST EXPENSIVE MOVIES|COST TO MAKE|List of most expensive films|Rank.*Title.*Cost|Title|Cost|1e6|$|film|1f4b8|tile|
anim|BIGGEST ANIMATED MOVIES|WORLDWIDE TICKET SALES|List of highest-grossing animated films|Peak.*Worldwide gross|Title|Worldwide gross|1|$|film|1f3a8|tile|
india|BIGGEST INDIAN MOVIES|IN CRORE RUPEES|List of highest-grossing Indian films|Language.*Year|Title|Worldwide gross|1|u CRORE|film|1f3a5|tile|
franch|RICHEST FRANCHISES EVER|TOTAL MONEY EARNED|List of highest-grossing media franchises|Franchise.*Total revenue|Franchise|Total revenue|1|$|film|1f9f8|tile|
games|BEST-SELLING VIDEO GAMES|COPIES SOLD|List of best-selling video games|Sales|Title|Sales|1e6|n COPIES|game|1f3ae|tile|
console|BEST-SELLING GAME CONSOLES|UNITS SOLD|List of best-selling game consoles|Units sold|Platform|Units sold|1|n SOLD|game|1f579-fe0f|tile|
yt|BIGGEST YOUTUBE CHANNELS|SUBSCRIBERS|List of most-subscribed YouTube channels|Subscribers|^Name|Subscribers|1e6|n SUBSCRIBERS|social|1f4fa|tile|Country
ytv|MOST-WATCHED YOUTUBE VIDEOS|VIEWS|List of most-viewed YouTube videos|Views \\(billions|Video name|Views|1e9|n VIEWS|social|25b6-fe0f|tile|
ytd|MOST DISLIKED YOUTUBE VIDEOS|BEFORE DISLIKES WERE HIDDEN|List of most-disliked YouTube videos|Dislike count|Title|Dislike count|1e6|n DISLIKES|social|1f44e|tile|
insta|MOST FOLLOWED PEOPLE ON INSTAGRAM|FOLLOWERS|List of most-followed Instagram accounts|Owner.*Followers|Owner|Followers|1e6|n FOLLOWERS|social|1f4f8|star|Country
tiktok|MOST FOLLOWED PEOPLE ON TIKTOK|FOLLOWERS|List of most-followed TikTok accounts|Owner.*Brand account.*Followers|Owner|Followers|1e6|n FOLLOWERS|social|1f3b5|star|Country
spot|MOST-PLAYED SONGS ON SPOTIFY|STREAMS|List of most-streamed songs on Spotify|Song.*Streams.*Release|Song|Streams|1e9|n STREAMS|music|1f3a7|tile|
build|TALLEST BUILDINGS|ON EARTH TODAY|List of tallest buildings|Name.*Height / m|Name|Height / m|1|u M|places|1f3d9-fe0f|tile|Country
peak|MOST VALUABLE COMPANIES EVER|HIGHEST VALUE REACHED|List of public corporations by market capitalization|Company.*Peak value|Company|Peak value|1e9|$|money|1f4c8|tile|
move|MOST EXPENSIVE FOOTBALL TRANSFERS|IN EUROS|List of most expensive association football transfers|Rank.*Player.*Fee \\(€|Player|Fee \\(€|1e6|n EUROS|football|26bd|star|
athl|HIGHEST-PAID ATHLETES|PAY AND ADVERTS, ONE YEAR|Forbes' list of the world's highest-paid athletes|Name.*Sport.*Total|Name|Total|1|$|sport|1f3c6|star|Country
adv|ATHLETES WHO EARN MOST FROM ADVERTS|ONE YEAR|Forbes' list of the world's highest-paid athletes|Name.*Sport.*Total|Name|Endorsements|1|$|sport|1f4e3|star|Country
actor|MOST MONEY FROM ONE MOVIE|ACTORS' PAY|List of highest-paid film actors|Actor.*Film.*Total income|Actor|Total income|1|$|film|1f3ad|star|
rev|COMPANIES THAT SELL THE MOST|SALES PER YEAR|List of largest companies by revenue|Name.*Revenue.*Profit|Name|Revenue|1e9|$|money|1f3ed|tile|Headquarters
prof|COMPANIES THAT MAKE THE MOST PROFIT|PROFIT PER YEAR|List of largest companies by revenue|Name.*Revenue.*Profit|Name|Profit|1e9|$|money|1f4b0|tile|Headquarters
emp|BIGGEST EMPLOYERS ON EARTH|WORKERS|List of largest employers|Employer.*Employees|Employer|Employees|1e6|n WORKERS|money|1f465|tile|Country
phones|BEST-SELLING PHONES EVER|ALL VERSIONS SOLD|List of best-selling mobile phones|Manufacturer.*Model.*million units|Manufacturer+Model|million units|1e6|n SOLD|tech|1f4f1|tile|
air|BUSIEST AIRPORTS|PASSENGERS PER YEAR|List of busiest airports by passenger traffic|Airport.*Total passengers|Location|Total passengers|1|n PASSENGERS|travel|1f6eb|land|Country
route|BUSIEST FLIGHT ROUTES|PASSENGERS PER YEAR|List of busiest passenger air routes|Airport 1.*Airport 2.*Distance|Airport 1+Airport 2|^20\\d\\d|1|n PASSENGERS|travel|2708-fe0f|tile|
pass|STRONGEST PASSPORTS|PLACES YOU CAN ENTER VISA-FREE|Henley Passport Index|rank.*Passport.*Visa-free|Passport|Visa-free|1|n PLACES|travel|1f6c2|land|Passport
passasia|STRONGEST PASSPORTS IN ASIA|PLACES YOU CAN ENTER VISA-FREE|Henley Passport Index|rank.*Passport.*Visa-free|Passport|Visa-free|1|n PLACES|travel|1f6c2|land:ASIA|Passport
passafr|STRONGEST PASSPORTS IN AFRICA|PLACES YOU CAN ENTER VISA-FREE|Henley Passport Index|rank.*Passport.*Visa-free|Passport|Visa-free|1|n PLACES|travel|1f6c2|land:AFRICA|Passport
passsea|STRONGEST PASSPORTS|IN SOUTH & SOUTHEAST ASIA|Henley Passport Index|rank.*Passport.*Visa-free|Passport|Visa-free|1|n PLACES|travel|1f6c2|land:SEASIA|Passport
wage|HIGHEST AVERAGE SALARIES|OECD COUNTRIES, PER YEAR|List of countries by average wage|Country.*20\\d\\d.*20\\d\\d|Country|^20\\d\\d|1|$|money|1f4b5|land|Country
minw|HIGHEST MINIMUM WAGES|FULL-TIME, PER YEAR|List of countries by minimum wage|Annual / Nominal|Country|Annual / Nominal|1|$|money|1fa99|land|Country
net|FASTEST HOME INTERNET|MEDIAN DOWNLOAD SPEED|List of countries by Internet connection speeds|Median download speed|Country|Median download speed|1|u MBPS|tech|1f310|land|Country
mob|FASTEST PHONE INTERNET|MEDIAN DOWNLOAD SPEED|List of countries by Internet connection speeds|Median download speed|Country|Median download speed|1|u MBPS|tech|1f4f6|land#1|Country
mega|BIGGEST CITIES ON EARTH|PEOPLE IN 2025|List of largest cities|City.*Country.*UN 20|City|UN 20|1|n PEOPLE|places|1f306|land|Country
soc|MOST-USED SOCIAL APPS|USERS EVERY MONTH|List of social platforms with at least 100 million active users|Name.*Monthly active users|Name|Monthly active users|1|n USERS|social|1f4f2|tile|
paint|MOST EXPENSIVE PAINTINGS|IN TODAY'S MONEY|List of most expensive paintings|Adjusted.*Name.*Artist|Name|Adjusted|1e6|$|fame|1f5bc-fe0f|tile|
team|RICHEST SPORTS TEAMS|TEAM VALUE|Forbes list of the most valuable sports teams|Rank.*Team.*Value|Team|Value|1e9|$|sport|1f3df-fe0f|tile|
nobel|MOST NOBEL PRIZES|BY COUNTRY|List of countries by Nobel laureates per capita|Country.*Number of Nobel|Country|Number of Nobel|1|n WINNERS|education|1f3c5|land|Country
car|CARS THAT BROKE THE SPEED RECORD|TOP SPEED, ROAD CARS|List of fastest production cars|Make and model.*Top speed|Make and model|Top speed|1|u KM/H|tech|1f3ce-fe0f|tile|
nbapts|NBA ALL-TIME TOP SCORERS|CAREER POINTS|List of NBA career scoring leaders|Rank.*Player.*Total points.*Games|Player|Total points|1|n POINTS|usa|1f3c0|star|
nbati|MOST NBA TITLES|CHAMPIONSHIPS WON|List of NBA champions|Team.*Wins.*Losses.*Apps|Team|Wins|1|n TITLES|usa|1f3c0|tile|
sbw|MOST SUPER BOWL WINS|NFL TEAMS|List of Super Bowl champions|Franchise.*Wins.*Losses|Franchise|Wins|1|n WINS|usa|1f3c8|tile|
nfltd|MOST NFL TOUCHDOWN PASSES|WHOLE CAREER|List of NFL career passing touchdowns leaders|Rank.*Player.*TDs|Player|TDs|1|n PASSES|usa|1f3c8|star|
nflyd|MOST NFL PASSING YARDS|WHOLE CAREER|List of NFL career passing yards leaders|Rank.*Player.*Yds|Player|Yds|1|u YARDS|usa|1f3c8|star|
mlbhr|MOST MLB HOME RUNS|WHOLE CAREER|List of Major League Baseball career home run leaders|Rank.*Player.*HR|Player|^HR|1|n HOME RUNS|usa|26be|star|
wsw|MOST WORLD SERIES WINS|MLB TEAMS|List of World Series champions|Team.*Wins.*Losses.*Apps|Team|Wins|1|n WINS|usa|26be|tile|
nflval|RICHEST NFL TEAMS|TEAM VALUE|Forbes list of the most valuable NFL teams|Rank.*Team.*State.*Value|Team|^Value|1|$|usa|1f3c8|tile|
uni|RICHEST PRIVATE COLLEGES|MONEY IN THE BANK, USA|List of colleges and universities in the United States by endowment|Rank.*Institution.*State.*FY20|Institution|FY20|1e9|$|usa|1f393|tile|
park|MOST VISITED NATIONAL PARKS|IN THE USA, PER YEAR|List of national parks of the United States|Name.*Recreation visitors|Name|Recreation visitors|1|n VISITORS|usa|1f3de-fe0f|tile|
stad|BIGGEST STADIUMS IN THE USA|SEATS|List of U.S. stadiums by capacity|Stadium.*Capacity|Stadium|Capacity|1|n SEATS|usa|1f3df-fe0f|tile|
bldg|TALLEST BUILDINGS IN THE USA|HEIGHT IN FEET|List of tallest buildings in the United States|Name.*Location.*Height ft.*Floors|Name|Height ft|1|u FEET|usa|1f3d9-fe0f|tile|
ffl|BIGGEST FAST FOOD CHAINS|RESTAURANTS WORLDWIDE|List of the largest fast food restaurant chains|Rank.*Name.*Number of locations|Name|Number of locations|1|n LOCATIONS|usa|1f354|tile|
contr|BIGGEST CONTRACTS IN SPORT|TOTAL VALUE|List of largest sports contracts|Name.*Organization.*Contract value|Name|Contract value|1|$|usa|270d-fe0f|star|
tour|BIGGEST CONCERT TOURS EVER|IN TODAY'S MONEY|List of highest-grossing concert tours|Rank.*Adjusted gross.*Artist.*Tour title|Artist|Adjusted gross|1|$|music|1f3a4|star|
cities|BIGGEST CITIES IN THE USA|PEOPLE TODAY|List of United States cities by population|Municipality.*ST.*estimate.*census|Municipality|estimate|1|n PEOPLE|usa|1f306|tile|
usrich|RICHEST AMERICANS|NET WORTH|List of wealthiest Americans by net worth|Rank.*Name.*Net worth|Name|Net worth|1e9|$|money|1f4b5|star|
uscomp|BIGGEST COMPANIES IN AMERICA|SALES PER YEAR|List of largest companies in the United States by revenue|Rank.*Name.*Revenue \\(USD millions|Name|Revenue \\(USD|1e6|$|money|1f3ec|tile|
stpop|BIGGEST US STATES|BY PEOPLE|List of U.S. states and territories by population|State or territory.*Census population|State or territory|Census population|1|n PEOPLE|usa|1f5fd|state|
stgdp|RICHEST US STATES|SIZE OF THE ECONOMY|List of U.S. states and territories by GDP|State or federal district.*Nominal GDP|State or federal|2025|1e6|$|usa|1f4b0|state|
stinc|US STATES WHERE FAMILIES EARN MOST|TYPICAL HOUSEHOLD, PER YEAR|List of U.S. states and territories by income|States and D.C.*2023.*2022.*2021|States and D|2023|1|$|usa|1f3e1|state|
stbil|US STATES WITH MOST BILLIONAIRES|PEOPLE|List of U.S. states by the number of billionaires|State.*Number of billionaires|State|Number of billionaires|1|n BILLIONAIRES|usa|1f911|state|
stlife|US STATES WHERE PEOPLE LIVE LONGEST|LIFE EXPECTANCY|List of U.S. states and territories by life expectancy|state.*2022 / overall|state|2022 / overall|1|u YEARS|usa|2764-fe0f|state|
starea|BIGGEST US STATES|BY LAND, SQUARE MILES|List of U.S. states and territories by area|State.*Land area / mi|State|Land area / mi|1|u SQ MI|usa|1f5fa-fe0f|state|'''.split('\n')]
NAMES={'United States':'us','United States of America':'us','UK':'gb','England':'gb-eng','Scotland':'gb-sct','South Korea':'kr','North Korea':'kp','Russia':'ru','Vietnam':'vn','Taiwan':'tw','Hong Kong':'hk','Macau':'mo','Turkey':'tr','Iran':'ir','Syria':'sy','Czech Republic':'cz','Czechia':'cz','Ivory Coast':'ci','Palestine':'ps','Kosovo':'xk','Bolivia':'bo','Venezuela':'ve','Tanzania':'tz','Moldova':'md','Laos':'la','Brunei':'bn','Eswatini':'sz','Micronesia':'fm','Netherlands':'nl','Puerto Rico':'pr','Cape Verde':'cv','DR Congo':'cd','North Macedonia':'mk','Vatican City':'va','East Timor':'tl'}
APT=dict(ATL='ATLANTA',DXB='DUBAI',HND='TOKYO HANEDA',DFW='DALLAS',PVG='SHANGHAI',ORD='CHICAGO',LHR='LONDON HEATHROW',IST='ISTANBUL',CAN='GUANGZHOU',DEN='DENVER',ICN='SEOUL',DEL='DELHI',LAX='LOS ANGELES',CDG='PARIS',SIN='SINGAPORE',AMS='AMSTERDAM',JFK='NEW YORK JFK',PEK='BEIJING',HKG='HONG KONG',FRA='FRANKFURT')
SKIP=dict(insta=('INSTAGRAM','NIKE','NATIONAL GEOGRAPHIC','REAL MADRID','REAL MADRID CF','FC BARCELONA','BARCELONA','UEFA CHAMPIONS LEAGUE','NASA'),tiktok=('TIKTOK','FIFA WORLD CUP','ESPN','CAPCUT','NETFLIX','REAL MADRID'))
def ccs():
    d=json.load(open(os.path.join(HERE,'node_modules/i18n-iso-countries/langs/en.json')))['countries'];o={}
    for c,n in d.items():
        for x in n if isinstance(n,list) else [n]: o[x.lower()]=c.lower()
    o.update({k.lower():v for k,v in NAMES.items()});return o
def num(s):
    """first real number in a cell: '$1,968–2,054' '160 million' '3.070 billion' '426 (429)' '431.072 km/h'"""
    m=re.search(r'(\d[\d,]*(?:\.\d+)?)\s*(?:[–-]\s*[\d,.]+\s*)?(trillion|billion|million|bn|m\b)?',s.replace('\xa0',' '))
    if not m: return None
    return float(m[1].replace(',',''))*{'trillion':1e12,'billion':1e9,'bn':1e9,'million':1e6}.get((m[2] or '').lower(),1)
def tidy(s,kind):
    s=re.sub(r'[†‡*⁂§¤#^]|\(\d+\)|\s*\((?:video game|film|[^)]*edition[^)]*)\)','',s);s=s.strip(' "“”\'').strip()
    s=re.sub(r'[^\x00-\u024f\u1e00-\u1eff\u2010-\u2026]+','',s).strip()
    if kind=='phones': s=re.sub(r'^Apple (?=iPhone)','',s).split(' and ')[0].split(',')[0].replace(' series','')
    s=s.replace('Industrial and Commercial Bank of China','ICBC').replace('United States Department','US Department').replace(' Corporation of China','').replace(' (India)','')
    if kind=='ytd': s=s.split(':')[0].split(' | ')[0]
    if len(s)>26: s=re.sub(r'\s*\(.*','',s)
    if len(s)>30 and ':' in s: s=s.split(':')[-1].strip() if len(s.split(':')[-1])>8 else s.split(':')[0]
    if len(s)>30: s=re.sub(r'\s+(?:of|and|the|&|with|for|in)$','',s[:30].rsplit(' ',1)[0],flags=re.I)
    return s.upper().replace('’',"'").strip(' -–"“”')
def look(kind,em,cc):
    if kind=='star': return dict(cc=cc,em=em,person=1,card='star')
    if kind=='state': return dict(card='state')
    if kind=='land' and cc: return dict(cc=cc)
    return dict(cc=cc,em=em,card='tile')
def wl(sp,sd,T0):
    idn,title,sub,page,head,nc,vc,k,fmt,cat,em,kind,cy=next(x for x in WL if x[0]==sp['i']);kind,_,nth=kind.partition('#');kind,_,reg=kind.partition(':')
    A=[t for t in WT.tables(page) if len(t['rows'])>=8 and re.search(head,' '.join(t['head']))]
    if len(A)<=int(nth or 0): return None
    t=A[int(nth or 0)];H=t['head'];col=lambda q:next((i for i,h in enumerate(H) if re.search(q,h)),None);N=[col(q) for q in nc.split('+')];v=col(vc);c=col(cy) if cy else None
    if v is None or None in N: return None
    CC=ccs();L={}
    for r in t['rows']:
        n=' – '.join(re.sub(r'\s*\(.*','',tidy(r[i],idn)) for i in N) if idn=='route' else ' '.join(tidy(r[i],idn) for i in N);x=num(r[v]);z=None
        if c is not None: q=re.sub(r'\[.*|\(.*|[*†‡]','',r[c]).strip().lower();z=CC.get(q) or next((CC[a] for a in sorted(CC,key=len,reverse=True) if len(a)>3 and q.startswith(a)),None)
        if idn=='air': n=APT.get(r[col('Code')][:3],re.sub(r' (?:INTERNATIONAL )?AIRPORT.*','',tidy(r[col('^Airport')],idn)))
        if kind=='state' and n.title().replace(' Of ',' of ') not in STATES: continue
        if idn in('sbw','wsw'): n=tidy(r[N[0]].split('/')[-1],idn)
        if idn=='uni': n=re.sub(r'THE TRUSTEES OF |^THE | UNIVERSITY.*|UNIVERSITY OF ','',n).replace('MASSACHUSETTS INSTITUTE','MIT').replace('PENNSYLVANIA','PENN')
        if idn=='mlbhr': n=re.sub(r'\s*\(.*','',n)
        if n in SKIP.get(idn,()) or re.match(r'AS OF |\$?\d+ BILLION|\d{3} \d{3}',n): continue
        if n and x and n not in('WORLD','TOTAL') and x*float(k)>L.get(n,(0,))[0]: L[n]=(x*float(k),z)
    if kind=='land' and cy in('Country','Passport') and nc in('Country','Passport'):
        L={n:q for n,q in L.items() if q[1]};C=S.countries();by={x['cc']:i for i,x in C.items()}
        if reg: ok=T0.REG[reg][1];L={n:q for n,q in L.items() if by.get(q[1]) in ok}
        L={(T0.nm(by[q[1]]) if q[1] in by else n):q for n,q in L.items()}
    o=sorted(L.items(),key=lambda q:-q[1][0])[:10]
    if len(o)<8 or o[0][1][0]<=0: return None
    S9=T0.staged([q[1][0] for q in o],sd);d=datetime.date.today()
    q=T0.race(title,sub,fmt,[(n,look(kind,em,z),S9[i]) for i,(n,(x,z)) in enumerate(o)],None,f"Wikipedia, {page.replace('List of ','')}, {d:%b %Y}",cat,em,sd,False,static=True)
    if kind=='land' and nc in('Country','Passport') and not reg:
        D=sorted({x[0] for x in L.values()},reverse=True);q['giants']=[[T0.nm(g),D.index(L[T0.nm(g)][0])+1] for g in T0.GIANT if T0.nm(g) in L]
    return q
# ---------- what the world looked up this week
TP={'movie':('MOST LOOKED-UP MOVIES','1f3ac','film',r'\bfilm\b',r'filmography|film series|franchise|film director|actor|actress|film producer|film studio|festival|genre|character|soundtrack|film company|production company'),
 'people':('MOST LOOKED-UP STARS','1f31f','fame',None,None),'tv':('MOST LOOKED-UP TV SHOWS','1f4fa','fame',r'television series|TV series|television show|sitcom|miniseries|streaming series|anime series',r'season|episode|character|channel|network|actor|actress'),
 'sport':('MOST LOOKED-UP ATHLETES','1f3c5','sport',None,None)}
NO=re.compile(r'xxx|\bsex|porn|nude|erotic|murder|kill|shoot|massacre|terror|rape|abuse|suicide|crime|criminal|convict|hitler|nazi|cannibal|assassin|war\b|escort|prostitut|onlyfans|adult (?:film|model)|politician|president|prime minister|religio|pope|prophet|activist|death|disaster|crash|victim',re.I)
NOF=re.compile(r'xxx|\bsex|porn|nude|erotic|nazi|murder|\brape|massacre|serial killer|suicide',re.I)
ATH=re.compile(r'footballer|cricketer|basketball|tennis|boxer|wrestler|racing driver|quarterback|golfer|athlete|martial artist|american football|baseball|ice hockey|swimmer|gymnast|chess|darts|runner|soccer',re.I)
def tp(sp,sd,T0):
    title,em,cat,yes,no=TP[sp['i']];bad=NO if yes is None else NOF;d=(DAY or datetime.datetime.now(datetime.timezone.utc).date())-datetime.timedelta(days=2);V=collections.Counter();n=0
    for k in range(7):
        x=d-datetime.timedelta(days=k)
        try: J=json.loads(S.get(f'https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{x:%Y/%m/%d}',60))
        except RuntimeError: continue
        n+=1
        for a in J['items'][0]['articles']:
            if not re.match(r'(Main_Page|[A-Z][a-z]+:|\.|-)',a['article']) or ':_' in a['article']: V[a['article']]+=a['views']
    if n<5: return None
    P=[a for a,_ in V.most_common(1000) if not bad.search(a)][:900];o=[]
    for i in range(0,len(P),50):
        j=json.loads(S.get('https://en.wikipedia.org/w/api.php?action=query&format=json&formatversion=2&prop=description|categories&cllimit=500&clcategories='+urllib.parse.quote('|'.join(['Category:Living people',f'Category:{d.year} deaths']))+'&titles='+urllib.parse.quote('|'.join(P[i:i+50])),60))['query']
        back={x['to']:x['from'] for x in j.get('normalized',[])}
        for g in j['pages']:
            t=g['title'];s=g.get('description') or '';C={c['title'] for c in g.get('categories',[])}
            if bad.search(s) or bad.search(t): continue
            ok='Category:Living people' in C and bool(ATH.search(s))==(sp['i']=='sport') and not re.search(r'coach|commentator|broadcaster|executive',s,re.I) if yes is None else re.search(yes,s,re.I) and not re.search(no,s,re.I) and 'Category:Living people' not in C
            if ok: o.append((tidy(re.sub(r'\s*\([^)]*\)$','',t),sp['i']),V[back.get(t,t).replace(' ','_')] or V[t.replace(' ','_')]))
        if len(o)>=14: break
    D={}
    for a,b in o: D[a]=max(D.get(a,0),b)
    o=sorted(D.items(),key=lambda q:-q[1])[:10]
    if len(o)<8: return None
    a=d-datetime.timedelta(days=6);w=f'{a:%b} {a.day} – {d:%b} {d.day}'.upper() if a.month!=d.month else f'{a:%b} {a.day}–{d.day}'.upper();S9=T0.staged([x[1] for x in o],sd)
    kind='star' if yes is None else 'tile'
    q=T0.race(title,f'THIS WEEK ON WIKIPEDIA, {w}','n VIEWS',[(n,look(kind,em,None),S9[i]) for i,(n,_) in enumerate(o)],None,f'Wikipedia page views, {w.title()} {d.year}',cat,em,sd,False,static=True);q['now']=1;return q
# ---------- what $1,000 became
FR=[('BITCOIN','CBBTCUSD','1fa99'),('ETHEREUM','CBETHUSD','1f48e'),('LITECOIN','CBLTCUSD','1f948'),('US TECH SHARES','NASDAQCOM','1f4bb'),('BIG US COMPANIES','SP500','1f4c8'),('US HOUSES','CSUSHPINSA','1f3e0'),('OIL','DCOILWTICO','1f6e2-fe0f'),('COFFEE BEANS','PCOFFOTMUSDM','2615'),('COCOA','PCOCOUSDM','1f36b'),('COPPER','PCOPPUSDM','1f529'),('BEEF','PBEEFUSDM','1f969')]
def iv(sp,sd,T0):
    a=sp['y']*12;R=[];end=0;D={}
    for n,i,em in FR:
        try: txt=S.get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={i}',60).decode()
        except RuntimeError: continue
        m={}
        for l in txt.split('\n')[1:]:
            q=l.strip().split(',')
            if len(q)==2 and re.fullmatch(r'\d+(\.\d+)?',q[1]): m[int(q[0][:4])*12+int(q[0][5:7])-1]=float(q[1])
        if a-1 in m or a in m: D[n]=(m,em);end=max(end,max(m))
    if len(D)<8: return None
    T=list(range(a,end+1))
    for n,(m,em) in D.items():
        b=m.get(a-1) or m[a];last=b;v=[]
        for t in T: last=m.get(t,last) if t>a else m.get(t,last);v.append(1000*last/b)
        v[0]=1000*(m.get(a) or b)/b;R.append((n,dict(em=em),v))
    q=T0.race('WHAT $1,000 BECAME',f"SINCE JANUARY {sp['y']}",'$',R,T,f"FRED, Federal Reserve Bank of St. Louis, to {T[-1]//12}",'money','1f4b5',sd,False);q['months']=1;q['facts']=[[x.replace(str(T[0]),str(T[0]//12)) for x in f] for f in q['facts']];q['note']='Past prices only, not advice.';return q
def mac(sp,sd,T0):
    L={};C=S.countries()
    for r in S.table('https://raw.githubusercontent.com/TheEconomist/big-mac-data/master/output-data/big-mac-full-index.csv'):
        if r['iso_a3'] in C and r['dollar_price']: L.setdefault(r['date'],{})[r['iso_a3']]=float(r['dollar_price'])
    d=max(L);o=sorted(L[d].items(),key=lambda q:q[1])[:10];R=sorted(L[d],key=lambda k:L[d][k])
    if len(o)<8: return None
    v=T0.staged([50/p for _,p in o],sd);q=T0.race('WHERE $50 BUYS THE MOST BURGERS','BIG MACS FOR $50','u BURGERS',[(T0.nm(k),dict(cc=C[k]['cc'],id=S.NUM[C[k]['cc']]),v[i]) for i,(k,_) in enumerate(o)],None,f'The Economist, Big Mac index, {d[:7]}','food','1f354',sd,False,static=True);q['giants']=[[T0.nm(g),R.index(g)+1] for g in T0.GIANT if g in R];return q
def jb(sp,sd,T0):
    _,title,sub,g,w,fmt=next(x for x in JB if x[0]==sp['i']);z=KIND[g];N=[n for n,j in JOBS.items() if not z or (j[2]!=z[1:] if z[0]=='!' else j[2]==z)]
    if len(N)>25: # ask live only about the front runners of the yearly table
        K=snap();N=sorted(N,key=lambda n:-(K.get(JOBS[n][0]+CODE[w]) or (0,0))[1])[:16]
    P,Y=pay(N,[w]);o=sorted(((n,P[n][w]) for n in N if P[n].get(w)),key=lambda q:-q[1])[:10]
    if len(o)<6: return None
    v=T0.staged([x[1] for x in o],sd);return T0.race(title,sub,fmt,[(n,dict(em=JOBS[n][1]),v[i]) for i,(n,_) in enumerate(o)],None,f'US Bureau of Labor Statistics, {Y}','jobs','1f4bc',sd,False,static=True)
def jv(sp,sd,T0):
    P,Y=pay([sp['a'],sp['b']],['MEAN','TOP','LOW','MID','WORKERS']);a,b=P[sp['a']],P[sp['b']];R=[]
    for w,t,f in(('MEAN','AVERAGE PAY','$'),('TOP','PAY OF THE TOP 10%','$'),('LOW','PAY OF THE LOWEST 10%','$'),('MID','PAY IN THE MIDDLE','$'),('WORKERS','PEOPLE DOING IT','n')):
        if a.get(w) and b.get(w): R.append(dict(t=t,a=a[w],b=b[w],fmt=f))
    if len(R)<4: return None
    if a.get('LOW') and b.get('LOW') and a.get('TOP') and b.get('TOP'): R.append(dict(t='ROOM TO GROW: TOP VS LOWEST',a=round(a['TOP']/a['LOW'],2),b=round(b['TOP']/b['LOW'],2),fmt='u TIMES'))
    return dict(vs=[dict(n=n,em=JOBS[n][1]) for n in(sp['a'],sp['b'])],rounds=R,title=f"{sp['a']} VS {sp['b']}",sub='JOB BATTLE IN THE USA',source=f'US Bureau of Labor Statistics, {Y}',cat='jobs',emoji='1f4bc')
# ---------- state against state
STATES='Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming'.split(',')
SV=[p.split('/') for p in 'Texas/California Florida/New York Ohio/Michigan Texas/Florida California/New York North Carolina/South Carolina Georgia/Florida Pennsylvania/New Jersey Washington/Oregon Arizona/Nevada Illinois/Wisconsin Texas/Oklahoma Alabama/Georgia Virginia/Maryland Massachusetts/New York Colorado/Utah California/Florida Tennessee/Kentucky Michigan/Illinois Minnesota/Wisconsin Alaska/Texas Louisiana/Mississippi Missouri/Kansas Indiana/Ohio New York/New Jersey Tennessee/Georgia California/Washington Hawaii/Alaska Pennsylvania/Ohio Arizona/Texas Virginia/North Carolina Nevada/California Alabama/Mississippi Connecticut/Massachusetts Montana/Wyoming Iowa/Nebraska Maine/New Hampshire North Dakota/South Dakota Idaho/Utah Vermont/New Hampshire Arkansas/Missouri West Virginia/Virginia Delaware/Rhode Island New Mexico/Arizona Colorado/Texas Oregon/California'.replace(' Carolina','_Carolina').replace('New ','New_').replace('North ','North_').replace('South ','South_').replace('West ','West_').replace('Rhode ','Rhode_').split(' ')]
SV=[[s.replace('_',' ') for s in p] for p in SV]
SR=[('PEOPLE','stpop','n',1),('SIZE OF THE ECONOMY','stgdp','$',1e6),('TYPICAL HOUSEHOLD INCOME','stinc','$',1),('MINIMUM WAGE PER HOUR','stwage','c',1),('BILLIONAIRES','stbil','n',1),('LIFE EXPECTANCY','stlife','u YEARS',1),('LAND, SQUARE MILES','starea','n',1)]
MW='stwage|HIGHEST MINIMUM WAGES IN THE USA|PER HOUR|Minimum wage in the United States|State.*Min. wage|State|Min. wage|1|$|usa|1fa99|state|'.split('|')
def stcol(i):
    _,_,_,page,head,nc,vc,k,*_=next(x for x in WL+[MW] if x[0]==i);t=next(t for t in WT.tables(page) if len(t['rows'])>=40 and re.search(head,' '.join(t['head'])));H=t['head'];a=next(j for j,h in enumerate(H) if re.search(nc,h));b=next(j for j,h in enumerate(H) if re.search(vc,h));o={}
    for r in t['rows']:
        n=re.sub(r'\s*\(.*|\[.*|[*†‡]','',r[a]).strip()
        if n in STATES and num(r[b]): o.setdefault(n,num(r[b])*float(k))
    return o
def st(sp,sd,T0):
    R=[];a,b=sp['a'],sp['b'];V={}
    for t,i,f,_ in SR:
        try: V[i]=stcol(i)
        except Exception as e: print('state list',i,repr(e)[:80]);continue
        if i=='stbil': V[i].setdefault(a,0);V[i].setdefault(b,0)
        if a in V[i] and b in V[i] and V[i][a]!=V[i][b]: R.append(dict(t=t,a=V[i][a],b=V[i][b],fmt=f))
    try: x,y=(round(V['stgdp'][s]/V['stpop'][s]) for s in(a,b));R.append(dict(t='ECONOMY PER PERSON',a=x,b=y,fmt='$'))
    except Exception: pass
    try: x,y=(round(V['starea'][s]*640/V['stpop'][s],2) for s in(a,b));x!=y and R.append(dict(t='ACRES OF LAND PER PERSON',a=x,b=y,fmt='r'))
    except Exception: pass
    if len(R)<5: return None
    r=__import__('random').Random(sd);must=[q for q in R if q['t'] in('PEOPLE','SIZE OF THE ECONOMY','TYPICAL HOUSEHOLD INCOME')];rest=[q for q in R if q not in must];r.shuffle(rest);w=sum(1 if q['a']>q['b'] else -1 for q in must);rest.sort(key=lambda q:0 if (q['a']>q['b'])!=(w>0) else 1);R=(must+rest)[:6] # the state that is behind gets its strong points shown too
    return dict(vs=[dict(n=n.upper(),card='state') for n in(a,b)],rounds=R,title=f"{a.upper()} VS {b.upper()}",sub='STATE BATTLE',source=f"Wikipedia state lists (Census, BEA), {datetime.date.today():%b %Y}",cat='usa',emoji='1f5fd')
GO=dict(st=st,wl=wl,tp=tp,iv=iv,bm=mac,jb=jb,jv=jv)
