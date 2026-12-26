"""Reads ranking tables from Wikipedia lists: plain rows of text, with merged cells filled in."""
import json,re,urllib.parse
from html.parser import HTMLParser
import sources as S
class P(HTMLParser):
    def __init__(s): super().__init__();s.T=[];s.st=[];s.skip=0;s.cap=0
    def handle_starttag(s,t,a):
        a=dict(a);c=a.get('class') or '';st=a.get('style') or ''
        if s.skip or t in('style','script','sup') or 'display:none' in st.replace(' ','') or 'sortkey' in c or 'reference' in c:
            if t not in('br','img','link','meta','hr','input','wbr'): s.skip+=1
            return
        if t=='table': s.st.append(dict(rows=[],cap='',ok='wikitable' in c))
        elif s.st:
            q=s.st[-1]
            if t=='tr': q['rows'].append([])
            elif t in('td','th') and q['rows']:
                n=lambda k:int(re.sub(r'\D','',a.get(k) or '1') or 1);q['rows'][-1].append(dict(x='',c=n('colspan'),r=n('rowspan'),h=t=='th',f=''));q['cell']=1
            elif t=='caption': s.cap=1
            elif t in('br','li','p','div') and q['rows'] and q['rows'][-1]: q['rows'][-1][-1]['x']+=' '
            elif t=='img' and q['rows'] and q['rows'][-1]: q['rows'][-1][-1]['f']+=(a.get('alt') or '')
    def handle_endtag(s,t):
        if s.skip:
            if t not in('br','img','link','meta','hr','input','wbr'): s.skip-=1
            return
        if t=='table' and s.st:
            q=s.st.pop()
            if q['ok']: s.T.append(q)
        elif t=='caption': s.cap=0
    def handle_data(s,d):
        if s.skip or not s.st: return
        q=s.st[-1]
        if s.cap: q['cap']+=d
        elif q['rows'] and q['rows'][-1]: q['rows'][-1][-1]['x']+=d
def tables(page):
    import datetime # the page as it stood two days ago: jokes and mistakes in busy lists are usually gone by then
    d=(datetime.date.today()-datetime.timedelta(days=2)).isoformat()+'T00:00:00Z'
    o=json.loads(S.get('https://en.wikipedia.org/w/api.php?action=query&prop=revisions&rvlimit=1&rvprop=ids&redirects=1&format=json&formatversion=2&rvstart='+d+'&titles='+urllib.parse.quote(page),60))['query']['pages'][0]['revisions'][0]['revid']
    j=json.loads(S.get(f'https://en.wikipedia.org/w/api.php?action=parse&prop=text&format=json&formatversion=2&disabletoc=1&disableeditsection=1&oldid={o}',60));p=P();p.feed(j['parse']['text']);out=[]
    for q in p.T:
        g={}
        for y,r in enumerate(q['rows']):
            x=0
            for c in r:
                while (y,x) in g: x+=1
                t=re.sub(r'\s+',' ',re.sub(r'\[[^\]]{0,12}\]','',c['x'])).strip()
                for a in range(min(c['r'],200)):
                    for b in range(min(c['c'],30)): g[y+a,x+b]=(t,c['h'])
                x+=c['c']
        if not g: continue
        W=max(k[1] for k in g)+1;H=len(q['rows']);R=[[g.get((y,x),('',False))[0] for x in range(W)] for y in range(H)];h=1
        while h<min(4,H) and sum(g.get((h,x),('',False))[1] for x in range(W))>=max(2,W*.7): h+=1
        out.append(dict(cap=q['cap'].strip(),head=[' / '.join(dict.fromkeys(R[k][x] for k in range(h) if R[k][x])) for x in range(W)],rows=R[h:]))
    return out
