"""One-time connect. You paste a Meta token (hidden), this stores it safely in GitHub and dresses up the Page."""
import getpass,json,os,subprocess,sys,urllib.parse
R='ShankarXD/versus-atlas';A='https://graph.facebook.com/v25.0';H=os.path.dirname(os.path.abspath(__file__))
NEED=['pages_show_list','pages_read_engagement','pages_manage_posts','pages_manage_metadata','instagram_basic','instagram_content_publish','business_management']
def api(m,p,d=None,f=None):
    # values go through stdin so the token never shows in the process list
    cfg=f'url = "{A}/{p}"\nrequest = {m}\n'+('get\n' if m=='GET' else '')
    for k,v in(d or {}).items():
        e=urllib.parse.quote(str(v),safe='');cfg+=(f'form-string = "{k}={str(v)}"\n' if f else f'data = "{k}={e}"\n')
    if f: cfg+=f'form = "source=@{f}"\n'
    r=subprocess.run(['curl','-sS','-m','90','-K','-'],input=cfg,capture_output=True,text=True)
    try:return json.loads(r.stdout)
    except Exception:return {'error':{'message':(r.stdout or r.stderr)[:200]}}
def env(p):
    try:return dict(l.strip().split('=',1) for l in open(os.path.expanduser(p)) if '=' in l and l[0]!='#')
    except OSError:return {}
print('\n=== Versus Atlas: connect ===\n\nPaste the token from Graph API Explorer, then press Enter. Nothing will show as you paste. That is normal.')
t=getpass.getpass('Token: ').strip()
have={x['permission'] for x in api('GET','me/permissions',{'access_token':t}).get('data',[]) if x['status']=='granted'};miss=[p for p in NEED if p not in have]
if not have: sys.exit('That token was not accepted. Copy it again and re-run.')
if miss: print('\n! Missing permissions:',', '.join(miss))
if {'pages_manage_posts','pages_show_list'}-have: sys.exit('Tick those in Explorer, press Generate Access Token again, then re-run this.')
e=env('~/CelebEngine/.env')
if e.get('FB_APP_ID') and e.get('FB_APP_SECRET'):
    print('Using the Meta app you already set up for HollyBollyism to make the token long-lasting...')
    l=api('GET','oauth/access_token',dict(grant_type='fb_exchange_token',client_id=e['FB_APP_ID'].strip('"\''),client_secret=e['FB_APP_SECRET'].strip('"\''),fb_exchange_token=t))
    if l.get('access_token'): t=l['access_token']
    else: sys.exit('Could not extend the token. In Explorer, choose the same Meta app you used for HollyBollyism (top right), then try again.\n'+l.get('error',{}).get('message',''))
else: sys.exit('Could not find your Meta app details in ~/CelebEngine/.env')
P=[p for p in api('GET','me/accounts',{'limit':100,'fields':'id,name,access_token,instagram_business_account{username}','access_token':t}).get('data',[]) if p['name']=='Versus Atlas']
if not P: sys.exit('The Versus Atlas Page is not included. In Explorer press Generate Access Token, choose "Edit settings", tick Versus Atlas, then re-run.')
p=P[0];k=p['access_token']
for n,v in(('FB_PAGE_ID',p['id']),('FB_PAGE_TOKEN',k)):
    if subprocess.run(['gh','secret','set',n,'-R',R],input=v,text=True).returncode: sys.exit('GitHub did not accept the secret.')
print('\nPage connected. Dressing it up...')
r=api('POST',f"{p['id']}/picture",{'access_token':k},H+'/brand/profile.jpg');print(' profile picture:',r.get('error',{}).get('message','done'))
r=api('POST',f"{p['id']}/photos",{'access_token':k,'published':'false'},H+'/brand/cover.jpg')
if r.get('id'): r=api('POST',p['id'],{'cover':r['id'],'access_token':k})
print(' cover:',r.get('error',{}).get('message','done'))
r=api('POST',p['id'],{'about':"6 data battles a day. Countries, money, animals, sport. Real numbers, one winner. Who's #1?",'access_token':k});print(' bio:',r.get('error',{}).get('message','done'))
ig=(p.get('instagram_business_account') or {}).get('username')
print('\nInstagram:','@'+ig+' is linked. Reels will go to both.' if ig else 'not linked yet. Facebook starts now, and Instagram joins by itself once you link it (then re-run this if it does not).')
subprocess.run(['gh','workflow','run','post.yml','-R',R]);print('\nAll set. The first reel is being made now. You can close this window.')
