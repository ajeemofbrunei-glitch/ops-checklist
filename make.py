import json, os, sys
from PIL import Image, ImageDraw
RED=(218,41,28); YEL=(255,199,44); DRED=(170,25,15); WHITE=(255,255,255)
BLUE=(10,79,138); CHAR=(39,37,31)
# Each app's icon uses the colours of its own front page:
# background, tile, tile shadow
THEME={'crew':(RED,YEL,DRED),'crewlog':(BLUE,WHITE,RED),'dashboard':(CHAR,YEL,RED)}
S=1024  # draw size, downscale later
def base(maskable,app):
    bg,tile,shadow=THEME[app]
    im=Image.new('RGBA',(S,S),bg+(255,))
    d=ImageDraw.Draw(im)
    # yellow tile; smaller on maskable to stay in safe zone
    t=0.50 if maskable else 0.62
    a=int(S*(1-t)/2); b=S-a
    d.rounded_rectangle([a+int(S*0.012),a+int(S*0.03),b+int(S*0.012),b+int(S*0.03)],radius=int(S*t*0.24),fill=shadow)
    d.rounded_rectangle([a,a,b,b],radius=int(S*t*0.24),fill=tile)
    return im,d,a,b
def lw(n): return max(2,int(n))
def clip(d,a,b):
    w=b-a; c=(a+b)/2
    x0=a+w*0.27; x1=b-w*0.27; y0=a+w*0.22; y1=b-w*0.20
    d.rounded_rectangle([x0,y0,x1,y1],radius=w*0.07,outline=RED,width=lw(w*0.075))
    # tick
    pts=[(a+w*0.37,a+w*0.52),(a+w*0.47,a+w*0.62),(a+w*0.64,a+w*0.43)]
    d.line(pts,fill=RED,width=lw(w*0.08),joint='curve')
    for p in pts[::2]: r=w*0.04; d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=RED)
def drop(d,a,b):
    w=b-a; cx=(a+b)/2
    # droplet: circle + triangle top
    r=w*0.20; cy=a+w*0.60
    o=w*0.055
    for col,k in ((RED,o),(WHITE,0)):
        rr=r+k
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=col)
        d.polygon([(cx,a+w*0.20-k*1.6),(cx-rr*0.93,cy-rr*0.35),(cx+rr*0.93,cy-rr*0.35)],fill=col)
    # small tick inside = clean hands
    d.line([(cx-r*0.45,cy+r*0.02),(cx-r*0.08,cy+r*0.38),(cx+r*0.5,cy-r*0.3)],fill=RED,width=lw(w*0.05),joint='curve')
def bars(d,a,b):
    w=b-a
    base_y=a+w*0.76; bw=w*0.13
    for i,h in enumerate([0.26,0.44,0.34]):
        x=a+w*0.24+i*w*0.19
        d.rounded_rectangle([x,base_y-w*h,x+bw,base_y],radius=w*0.03,fill=RED)
    d.line([(a+w*0.20,base_y+w*0.04),(b-w*0.20,base_y+w*0.04)],fill=RED,width=lw(w*0.04))
G={'crew':clip,'crewlog':drop,'dashboard':bars}
out=OUT=sys.argv[1]
for app,fn in G.items():
    os.makedirs(f'{out}/{app}/icons',exist_ok=True)
    for mk in (False,True):
        im,d,a,b=base(mk,app); fn(d,a,b)
        for sz in ((192,512) if not mk else (192,512)):
            name=f"icon-{sz}{'-maskable' if mk else ''}.png"
            im.resize((sz,sz),Image.LANCZOS).save(f'{out}/{app}/icons/{name}')
        if not mk:
            im.resize((180,180),Image.LANCZOS).convert('RGB').save(f'{out}/{app}/icons/apple-touch-icon.png')
            im.resize((48,48),Image.LANCZOS).save(f'{out}/{app}/icons/favicon.png')
EXEC='https://script.google.com/macros/s/AKfycbxC5DGzwHXkRuNWZoLPhN59Ado11xm0klv1BRD2Dgf7lU9M53eazz7QRq-0Sq2KpLHQ/exec'
VER='6'
APPS=[
 dict(id='crew',bg='#DA291C',name='Operational Checklist',short='Checklist',q='',desc='Crew checklists for McDonald\'s Brunei stores'),
 dict(id='crewlog',bg='#0A4F8A',name='Daily Crew Log',short='Crew Log',q='?page=crewlog',desc='Pre-Op and Handwash log'),
 dict(id='dashboard',bg='#27251F',name='Checklist Dashboard',short='Dashboard',q='?page=dashboard',desc='Manager dashboard for the Operational Checklist'),
]
RED='#DA291C'
PAGE=r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; frame-src https://script.google.com https://*.google.com https://*.googleusercontent.com; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>{name}</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="{red}">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{short}">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" href="icons/favicon.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="stylesheet" href="app.css">
</head><body>
<iframe id="app" title="{name}" allow="camera; microphone; autoplay; clipboard-write; fullscreen"></iframe>
<div class="cover" id="splash"><div><img src="icons/icon-192.png" alt=""><h1>{name}</h1><p id="msg">Loading…</p><div class="dots"><i></i><i></i><i></i></div></div></div>
<div class="cover" id="offline"><div><img src="icons/icon-192.png" alt=""><h1>No internet</h1><p>The app needs internet to load and save.<br>Check the Wi-Fi, then try again.</p><button id="retry">Try again</button></div></div>
<div class="cover" id="install"><div><img src="icons/icon-192.png" alt=""><h1>Install {short}</h1><p id="instmsg">Add {name} to this device so it opens like an app.</p><button id="instbtn" disabled>Getting ready…</button><br><button id="instskip" class="skip">Not now</button></div></div>
<script src="app.js"></script>
</body></html>
'''
# Styles and script live in their own files so the security policy above
# can block inline code: only the site's own files may run or style the page.
CSS=r'''*{{box-sizing:border-box}}
html,body{{margin:0;height:100%;background:{red};overflow:hidden;font:600 16px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#fff}}
#app{{position:fixed;inset:0;width:100%;height:100%;border:0;background:{red};padding-top:env(safe-area-inset-top)}}
.cover{{position:fixed;inset:0;display:grid;place-items:center;text-align:center;background:{red};padding:24px;transition:opacity .3s}}
.cover.off{{opacity:0;pointer-events:none}}
.cover img{{width:112px;height:112px;border-radius:26px}}
.cover h1{{font-size:26px;margin:18px 0 6px}}
.cover p{{margin:0;opacity:.9}}
.cover button{{margin-top:20px;font:800 17px system-ui,sans-serif;background:#FFC72C;color:#27251F;border:0;border-radius:14px;padding:14px 28px;min-height:48px}}
.dots i{{display:inline-block;width:9px;height:9px;margin:14px 4px 0;border-radius:50%;background:#FFC72C;animation:b 1s infinite alternate}}
.dots i:nth-child(2){{animation-delay:.2s}}.dots i:nth-child(3){{animation-delay:.4s}}
@keyframes b{{to{{opacity:.25}}}}
@media (prefers-reduced-motion:reduce){{.dots i{{animation:none}}}}
#offline{{display:none}}
#install{{display:none}}
#install.show{{display:grid}}
#install .skip{{background:none;color:#fff;font-weight:600;text-decoration:underline;padding:8px 16px;margin-top:8px}}
#instbtn:disabled{{opacity:.6}}
'''
JS=r'''{{
const EXEC={exec};
const START=EXEC+{q};
const frame=document.getElementById('app');
const splash=document.getElementById('splash');
const off=document.getElementById('offline');
let loaded=false;
function go(url){{
  if(!navigator.onLine){{off.style.display='grid';return}}
  off.style.display='none';loaded=false;splash.classList.remove('off');
  frame.src=url;
  setTimeout(()=>{{if(!loaded)document.getElementById('msg').textContent='Still loading… a slow connection can take a little longer.'}},12000);
}}
frame.addEventListener('load',()=>{{loaded=true;setTimeout(()=>splash.classList.add('off'),400)}});
// The app asks the shell to open another of its pages (Crew Log, Dashboard, back to checklist).
addEventListener('message',e=>{{
  const d=e.data;
  if(!d||d.oc!=='nav'||typeof d.url!=='string')return;
  if(!/\.googleusercontent\.com$/.test(new URL(e.origin).host))return;
  if(d.url.indexOf(EXEC)!==0)return;
  go(d.url);
}});
addEventListener('offline',()=>{{off.style.display='grid'}});
addEventListener('online',()=>{{if(off.style.display==='grid')go(frame.src||START)}});
document.getElementById('retry').onclick=()=>go(frame.src||START);
go(START);
// Install: Chrome's install box can only be opened by this page, so the
// front page's Install buttons (#install) and the app's own "Install App"
// button (it sends {{oc:'install'}}) both come here.
let deferred=null;const askers=new Set();
const inst=document.getElementById('install'),ib=document.getElementById('instbtn'),im=document.getElementById('instmsg');
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
const ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
function tell(){{const can=!standalone&&(!!deferred||ios);askers.forEach(w=>{{try{{w.postMessage({{oc:'install-state',can}},'*')}}catch(_){{}}}})}}
function steps(){{ib.style.display='none';im.textContent=ios?'On iPhone or iPad: tap Share, then Add to Home Screen.':'Tap ⋮ in Chrome, then Install app or Add to Home screen. If it is already installed, open it from your Home screen.'}}
const done=()=>{{im.textContent='Installed. Open it from your Home screen.';ib.style.display='none';deferred=null;tell()}};
function card(){{inst.classList.add('show');if(deferred){{ib.disabled=false;ib.textContent='Install';ib.style.display=''}}else setTimeout(()=>{{if(!deferred)steps()}},4000)}}
async function install(){{if(!deferred){{card();return}}const d=deferred;d.prompt();const r=await d.userChoice;deferred=null;if(r.outcome==='accepted')done();else tell()}}
addEventListener('beforeinstallprompt',e=>{{e.preventDefault();deferred=e;ib.disabled=false;ib.textContent='Install';ib.style.display='';tell()}});
addEventListener('appinstalled',done);
addEventListener('message',e=>{{
  const d=e.data;
  if(!d||(d.oc!=='install'&&d.oc!=='install-check'))return;
  if(!/\.googleusercontent\.com$/.test(new URL(e.origin).host))return;
  if(e.source)askers.add(e.source);
  if(d.oc==='install-check')tell();else if(!standalone)install();
}});
if(location.hash==='#install'&&!standalone)card();
ib.onclick=install;
document.getElementById('instskip').onclick=()=>{{inst.classList.remove('show');history.replaceState(null,'',location.pathname+location.search)}};
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{{}});
}}
'''
SW=r'''// Keeps the app's own shell (this page, icons) on the device so it opens fast
// and can show a "No internet" screen. Checklist data is never cached here.
const C='oc-{id}-v{ver}';
const FILES=['./','index.html','app.css','app.js','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/favicon.png','icons/apple-touch-icon.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==C&&n.startsWith('oc-{id}-')).map(n=>caches.delete(n)))));self.clients.claim()}});
self.addEventListener('fetch',e=>{{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return; // Google's pages go straight to the network
  e.respondWith(fetch(e.request).then(r=>{{const c=r.clone();caches.open(C).then(x=>x.put(e.request,c));return r}}).catch(()=>caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||caches.match('index.html'))));
}});
'''
for a in APPS:
    d=f"{OUT}/{a['id']}"; os.makedirs(d,exist_ok=True)
    open(f'{d}/index.html','w').write(PAGE.format(name=a['name'],short=a['short'],red=a['bg'],exec=json.dumps(EXEC),q=json.dumps(a['q'])))
    open(f'{d}/app.css','w').write(CSS.format(red=a['bg']))
    open(f'{d}/app.js','w').write(JS.format(exec=json.dumps(EXEC),q=json.dumps(a['q'])))
    open(f'{d}/sw.js','w').write(SW.format(id=a['id'],ver=VER))
    man=dict(id='./',name=a['name'],short_name=a['short'],description=a['desc'],start_url='./',scope='./',display='standalone',
      orientation='any',background_color=a['bg'],theme_color=a['bg'],lang='en',
      icons=[dict(src='icons/icon-192.png',sizes='192x192',type='image/png',purpose='any'),
             dict(src='icons/icon-512.png',sizes='512x512',type='image/png',purpose='any'),
             dict(src='icons/icon-192-maskable.png',sizes='192x192',type='image/png',purpose='maskable'),
             dict(src='icons/icon-512-maskable.png',sizes='512x512',type='image/png',purpose='maskable')])
    json.dump(man,open(f'{d}/manifest.webmanifest','w'),indent=2)
open(f'{OUT}/.nojekyll','w').write('')
# Styles for the front page (index.html), kept in a file for the same reason
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'home.css'),f'{OUT}/home.css')
print('built')
