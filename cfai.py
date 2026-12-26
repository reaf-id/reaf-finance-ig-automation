"""Buat foto ilustrasi (Cloudflare Workers AI) untuk Senin & Rabu, sampai 6 bulan ke depan, di media/.
Hapus yang tidak cocok lalu jalankan lagi: dibuat ulang dengan adegan lain."""
import os,io,json,glob,base64,random,datetime as dt,requests
from PIL import Image,ImageDraw,ImageOps
URL=f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID'].strip()}/ai/run/@cf/black-forest-labs/flux-1-schnell"
KEY={'Authorization':'Bearer '+os.environ['CF_API_TOKEN'].strip()}
S=['a glass of iced coffee','a smartphone lying next to a card payment terminal','a leather wallet with a few banknotes','a grocery bag with fresh vegetables','hands writing in a small notebook','a ceramic piggy bank with coins','a long shopping receipt','a motorcycle parked by the road','a bowl of noodles at a street food stall','house keys with a keychain','a desk calendar with a pen','a lunch box with home cooked rice','a laptop and a cup of tea','a backpack on a chair','stacked coins beside a small plant','a woven basket at a traditional market','a stack of bill envelopes','a wrapped gift box']
T=['on a wooden table','in a small Indonesian apartment','at a cozy cafe','on a sunny terrace','on a clean kitchen counter','beside a window','on a linen tablecloth','on a city street at dusk']
L=['soft morning light','warm golden hour light','bright natural daylight','moody evening light','soft overcast light','warm lamp light']
os.makedirs('media',exist_ok=True)
C=json.load(open('media/credits.json')) if os.path.exists('media/credits.json') else {}
def dhash(im):
    g=list(im.convert('L').resize((9,8)).getdata())
    return sum(1<<(r*8+c) for r in range(8) for c in range(8) if g[r*9+c]>g[r*9+c+1])
HS=[dhash(Image.open(p)) for p in glob.glob('media/2*.jpg')]
first=dt.date(2026,12,28)
start=max(dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date(),first)
months,gagal={},[]
for x in range(int(os.getenv('DAYS') or 182)):
    d=start+dt.timedelta(x);w,k=divmod((d-first).days,7)
    if k not in(0,2):continue
    path=f'media/{d}.jpg';i=w*2+(k==2)
    try:
        if not os.path.exists(path):
            redo=str(d) in C
            for coba in range(3):
                s,t,l=(random.choice(S),random.choice(T),random.choice(L)) if redo or coba else (S[i%18],T[i*5%8],L[i*7%6])
                r=requests.post(URL,headers=KEY,timeout=180,json={'prompt':f'Photorealistic photograph of {s} {t}, {l}, shallow depth of field, centered composition, no faces, no text, no logos','steps':6,'seed':random.randint(1,999999)})
                if r.status_code!=200:raise RuntimeError(f'{r.status_code} {r.text[:200]}')
                j=r.json();im=Image.open(io.BytesIO(base64.b64decode((j.get('result') or j)['image']))).convert('RGB')
                h=dhash(im)
                if all(bin(h^o).count('1')>10 for o in HS):break   # tolak yang mirip
            else:raise RuntimeError('masih mirip, jalankan lagi')
            HS.append(h);im.save(path,quality=90);C[str(d)]='Ilustrasi dibuat dengan AI.'
        t=ImageOps.fit(Image.open(path).convert('RGB'),(270,338));g=ImageDraw.Draw(t);g.rectangle((0,0,270,28),fill='black');g.text((8,8),str(d),fill='white')
        months.setdefault(str(d)[:7],[]).append(t)
    except Exception as e:gagal.append(f'{d}: {e}')
json.dump(C,open('media/credits.json','w'),indent=1)
for m,P in months.items():
    s=Image.new('RGB',(1620,338*((len(P)+5)//6)),'white')
    for i,t in enumerate(P):s.paste(t,((i%6)*270,(i//6)*338))
    s.save(f'media/preview-{m}.jpg',quality=85)
print('gagal:',len(gagal),*gagal[:5],sep='\n')
if gagal and not months:raise SystemExit('Semua gagal. Cek secret CF_API_TOKEN dan CF_ACCOUNT_ID.')
