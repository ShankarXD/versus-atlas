"""One-time connect. You paste a Meta token (hidden), this stores it safely in GitHub."""
import getpass,json,os,subprocess,sys,time,urllib.parse
R='ShankarXD/versus-atlas';A='https://graph.facebook.com/v25.0';H=os.path.dirname(os.path.abspath(__file__))
NEED=['pages_show_list','pages_read_engagement','pages_manage_posts','instagram_basic','instagram_content_publish','business_management']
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
def ask(label):
    """Use the token you just copied. Nothing is shown on screen, and the clipboard is cleared afterwards."""
    input(label+'\nCopy it, then press Enter here (no need to paste). ')
    v=subprocess.run(['pbpaste'],capture_output=True,text=True).stdout.strip()
    if not v.startswith('EAA') or ' ' in v or len(v)<60: v=getpass.getpass('That did not look like a token. Paste it here (it stays hidden): ').strip()
    subprocess.run(['pbcopy'],input='',text=True);return v
print('\n=== Versus Atlas: connect ===\n')
t=ask('STEP 1: in the Graph API Explorer tab, press Generate Access Token, then the copy button.')
have={x['permission'] for x in api('GET','me/permissions',{'access_token':t}).get('data',[]) if x['status']=='granted'};miss=[p for p in NEED if p not in have]
if not have: sys.exit('That token was not accepted. Copy it again and re-run.')
if miss: print('\n! Missing permissions:',', '.join(miss))
if {'pages_manage_posts','pages_show_list'}-have: sys.exit('Tick those in Explorer, press Generate Access Token again, then re-run this.')
info=api('GET','debug_token',{'input_token':t,'access_token':t}).get('data',{});e=env('~/CelebEngine/.env');q=lambda k:e.get(k,'').strip('"\'')
if info.get('expires_at',1)!=0 and info.get('expires_at',1)-time.time()<5*86400:
    l={}
    if q('FB_APP_ID') and q('FB_APP_ID')==str(info.get('app_id')): l=api('GET','oauth/access_token',dict(grant_type='fb_exchange_token',client_id=q('FB_APP_ID'),client_secret=q('FB_APP_SECRET'),fb_exchange_token=t))
    if l.get('access_token'): t=l['access_token']
    else:
        subprocess.run(['open','https://developers.facebook.com/tools/debug/accesstoken/'])
        subprocess.run(['pbcopy'],input=t,text=True)
        t=ask('\nSTEP 2: make it last. In the page that just opened: paste (Cmd+V), press Debug, scroll down,\npress "Extend Access Token", then copy the NEW long token.')
P=[p for p in api('GET','me/accounts',{'limit':100,'fields':'id,name,access_token,instagram_business_account{username}','access_token':t}).get('data',[]) if p['id']=='61597804838367' or p['name']=='Versus Atlas']
if not P: sys.exit('The Versus Atlas Page is not included. In Explorer press Generate Access Token, choose "Edit settings", tick Versus Atlas, then re-run.')
p=P[0];k=p['access_token']
for n,v in(('FB_PAGE_ID',p['id']),('FB_PAGE_TOKEN',k)):
    if subprocess.run(['gh','secret','set',n,'-R',R],input=v,text=True).returncode: sys.exit('GitHub did not accept the secret.')
print('\nPage connected.')
ig=(p.get('instagram_business_account') or {}).get('username')
print('\nInstagram:','@'+ig+' is linked. Reels will go to both.' if ig else 'not linked yet. Facebook starts now, and Instagram joins by itself once you link it (then re-run this if it does not).')
subprocess.run(['gh','workflow','run','post.yml','-R',R]);print('\nAll set. The first reel is being made now. You can close this window.')
