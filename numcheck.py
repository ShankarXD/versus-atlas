"""Is every figure in a spoken line true to the facts it was written from? Reads digits, words, slang and rounding ("over half a mill")."""
import re
ON=dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(),range(20)))
TE=dict(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(),range(20,100,10)))
SC=dict(thousand=1e3,grand=1e3,thousands=1e3,mil=1e6,mill=1e6,million=1e6,millions=1e6,bil=1e9,billion=1e9,billions=1e9,trillion=1e12,trillions=1e12)
OV={'over','above','plus','past','than','beyond','least'};UN={'almost','nearly','under','below','shy','practically','close'}
def read(s):
    """-> [(value, had a scale word, word before, word after)]"""
    s=re.sub(r'(?<=\d),(?=\d)','',s.lower()).replace('×',' times ').replace('%',' percent ').replace('-',' ').replace('–',' ').replace('$',' ')
    s=re.sub(r'(\d)([kmbt])\b',lambda m:m[1]+' '+dict(k='thousand',m='million',b='billion',t='trillion')[m[2]],s)
    w=re.findall(r"\d+(?:\.\d+)?|[a-z']+",s);o=[];i=0
    while i<len(w):
        j=i;v=None;sc=False
        if re.match(r'\d',w[i]): v=float(w[i]);j=i+1
        elif w[i]=='half' and w[i+1:i+2] in(['a'],['of']) and w[i+2:i+3] and w[i+2] in SC: v=.5;j=i+2
        elif w[i] in('a','couple') and i+1<len(w) and (w[i+1]=='hundred' or w[i+1] in SC) : v=1.;j=i+1
        elif w[i] in ON or w[i] in TE:
            g=[]
            while j<len(w) and (w[j] in ON or w[j] in TE):
                if w[j] in TE: g.append(TE[w[j]]);j+=1
                elif g and g[-1]>=20 and g[-1]%10==0 and 0<ON[w[j]]<10: g[-1]+=ON[w[j]];j+=1
                else: g.append(ON[w[j]]);j+=1
            v=float(g[0]) if len(g)==1 else float(''.join(f'{x:02d}' if k else str(x) for k,x in enumerate(g)))if g[0]>=10 or len(g)==2 and g[1]>=10 else float(''.join(map(str,g)))
        if v is None: i+=1;continue
        if j+1<len(w) and w[j]=='point' and (w[j+1] in ON or w[j+1].isdigit()):
            d='';j+=1
            while j<len(w) and (w[j] in ON or w[j] in TE or w[j].isdigit()): d+=str(ON.get(w[j],TE.get(w[j],w[j])));j+=1
            v=float(f'{int(v)}.{d}')
        if j<len(w) and w[j]=='hundred':
            v*=100;j+=1;sc=True;q=j+(w[j:j+1]==['and'])
            if q<len(w) and (w[q] in TE or w[q] in ON):
                x=TE.get(w[q],ON.get(w[q]));j=q+1
                if x>=20 and j<len(w) and 0<ON.get(w[j],0)<10: x+=ON[w[j]];j+=1
                v+=x
        while j<len(w) and w[j] in SC: v*=SC[w[j]];sc=True;j+=1
        # "four hundred fifty four thousand nine hundred forty", "a million and a half"
        if w[j:j+3]==['and','a','half'] and sc: v*=1.5;j+=3
        o.append([v,sc,set(w[max(0,i-3):i]),w[j] if j<len(w) else '',i,j]);i=j
    R=[]
    for x in o:
        if R and x[4]-R[-1][5]<=(1 if w[R[-1][5]:x[4]]==['and'] else 0) and R[-1][1] and R[-1][0]>=1000 and x[0]<1000: R[-1][0]+=x[0];R[-1][5]=x[5];R[-1][3]=x[3]
        else: R.append(x)
    return [(a,b,c,d) for a,b,c,d,*_ in R]
def true(line,facts):
    K=[x[0] for x in read(facts) if x[0]>0];rat=[a/b for a in K for b in K if a>b];dif=[a-b for a in K for b in K if a>b]
    # shares of the full figures as well as "381,530" said as "381"
    for v,sc,bef,aft in read(line):
        if v in(0,100) and not sc or v==1 and not sc: continue
        times=aft in('times','percent')
        if v<=10 and not sc and not times: continue
        if aft=='times': 
            if any(v*.94<=r<=v*1.2 for r in rat) or any(abs(k-v)<=.05*v for k in K): continue
            return False
        if aft=='percent' and any(abs((r-1)*100-v)<=2 for r in rat): continue
        lo,hi=(.97,1.35) if bef&OV else (.88,1.03) if bef&UN else (.95,1.05)
        if any(v*lo<=k<=v*hi for k in K) or any(v*.95<=d<=v*1.12 for d in dif): continue
        return False
    for q,a,b in((r'\b(?:twice|double|doubles|doubled)\b',1.8,2.7),(r'\b(?:triple|triples|tripled)\b',2.7,3.8)):
        if re.search(q,line.lower()) and not any(a<=r<=b for r in rat) and not any(a<=k<=b for k in K): return False
    return True
if __name__=='__main__':
    f='third place: Radiologist with $381,530.'
    T=[("Radiologists take third with thirty-eight grand more.",f,0),("Radiologists, third, with over three hundred eighty grand.",f,1),("Third is Radiologist on 381,530 dollars",f,1),("almost four hundred thousand",f,1),
       ("And number one is Children's Surgeon at over half a mill!",'number one: Children\'s Surgeon with $502,050. highest paid',1),("Orthopedic surgeons missed top three with over three hundred grand!",'Outside the top three: Surgeon $373,930, Orthopedic Surgeon $373,570, Anesthesiologist $360,570',1),
       ("four hundred fifty-four thousand nine hundred forty dollars",'Heart Doctor with $454,940.',1),("eleven billion tonnes, wow",'China with 10,893 million tonnes',1),("eleven million tonnes",'China with 10,893 million tonnes',0),
       ("a trillion and a half",'$1.52 trillion',1),("from twenty twenty to twenty twenty-six",'from 2020 to 2026',1),("since nineteen ninety",'from 1990 to 2024',1),("one point four five billion people",'India: 1.45 billion',1),
       ("That is twice as many",'A 200, B 98',1),("double the pay",'A $300, B $280',0),("nearly five times more",'A 490, B 100',1),("nine times more",'A 490, B 100',0),("no way, two of them?",f,1),("681 million, that's insane",'681 million followers',1),("six hundred eighty-one million",'681 million followers',1),("two hundred ninety-eight million people",'298 million followers',1),
       ("a hundred and ninety-two places",'Singapore with 192 places.',1),("twenty-one burgers",'Indonesia with 21 burgers',1),("12 grand from one thousand",'What $1,000 became. Ethereum with $12,353.',1),("two thousand and five",'from 2005 to 2020',1)]
    for l,k,w in T: print('ok ' if true(l,k)==bool(w) else 'BAD',w,l,read(l) if true(l,k)!=bool(w) else '')
