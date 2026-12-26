"""Ambil foto/klip Pexels sampai 6 bulan ke depan ke media/. File yang sudah ada tidak ditimpa.
Hapus file yang tidak cocok lalu jalankan lagi: diganti dengan yang lain."""
import os,io,json,time,glob,subprocess,datetime as dt,requests
from PIL import Image,ImageDraw,ImageOps
KEY={'Authorization':os.environ['PEXELS_API_KEY']}
# benda, tangan, tampak belakang: hindari wajah
Q=['coffee cup on table','hands paying with phone','wallet and cash hands','grocery bag','hands writing notebook','piggy bank coins','receipt on desk','motorcycle city back view','hands cooking at home','laptop desk night','market stall vegetables','hands counting coins','shopping cart aisle','house keys on table','calendar and pen','street food stall','backpack walking back view','hands packing lunch box','phone on cafe table','family home dining table']
os.makedirs('media',exist_ok=True)
def load(p,d): return json.load(open(p)) if os.path.exists(p) else d
C=load('media/credits.json',{});used=set(load('media/used.json',[]))
def dhash(im):
    g=list(im.convert('L').resize((9,8)).getdata())
    return sum(1<<(r*8+c) for r in range(8) for c in range(8) if g[r*9+c]>g[r*9+c+1])
HS=load('media/hashes.json',[])
first=dt.date(2026,12,28)
start=max(dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date(),first)
months,gagal={},[]
for i in range(int(os.getenv('DAYS') or 182)):
    d=start+dt.timedelta(i);n=(d-first).days;w,k=n//7,n%7
    if k not in(0,1,2,4) or (k==4 and w<len(glob.glob('media/demo-*.mp4'))):continue   # Senin & Rabu foto, Selasa klip
    video=k in(1,4);path=f"media/{d}.{'mp4' if video else 'jpg'}"
    try:
        if not os.path.exists(path):
            url='https://api.pexels.com/videos/search' if video else 'https://api.pexels.com/v1/search'
            it=None
            for page in (1,2,3):
                r=requests.get(url,headers=KEY,params=dict(query=Q[(w*3+k)%len(Q)],orientation='portrait',per_page=30,page=page),timeout=60);r.raise_for_status()
                for x in r.json()['videos' if video else 'photos']:
                    if f"{int(video)}-{x['id']}" in used:continue
                    h=dhash(Image.open(io.BytesIO(requests.get(x['image'] if video else x['src']['tiny'],timeout=60).content)))
                    if all(bin(h^o).count('1')>10 for o in HS):it=x;HS.append(h);break   # tolak yang mirip
                if it:break
            if not it:raise RuntimeError('tidak ada hasil baru')
            if video:
                f=min((x for x in it['video_files'] if x['file_type']=='video/mp4' and x['width']),key=lambda x:abs(x['width']-1080))
                src,who=f['link'],it['user']['name']
            else:src,who=it['src']['large2x'],it['photographer']
            open('/tmp/dl','wb').write(requests.get(src,timeout=180).content)
            if video:   # perkecil supaya repo tidak bengkak
                subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/dl','-t','12','-an','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30','-c:v','libx264','-preset','veryfast','-crf','27',path],check=True)
            else:
                im=Image.open('/tmp/dl').convert('RGB');im.thumbnail((1440,2160));im.save(path,quality=86)
            used.add(f"{int(video)}-{it['id']}");C[str(d)]=f"{'Video' if video else 'Foto'}: {who} / Pexels"
            time.sleep(1)
        if video:
            subprocess.run(['ffmpeg','-v','error','-y','-ss','1','-i',path,'-frames:v','1','/tmp/t.jpg'],check=True);im=Image.open('/tmp/t.jpg')
        else:im=Image.open(path)
        t=ImageOps.fit(im.convert('RGB'),(270,380));g=ImageDraw.Draw(t);g.rectangle((0,0,270,30),fill='black');g.text((8,8),f"{d} {'VIDEO' if video else 'FOTO'}",fill='white')
        months.setdefault(str(d)[:7],[]).append(t)
    except Exception as e:
        gagal.append(f'{d}: {e}')
        if os.path.exists(path) and str(d) not in C:os.remove(path)
json.dump(C,open('media/credits.json','w'),indent=1);json.dump(sorted(used),open('media/used.json','w'));json.dump(HS,open('media/hashes.json','w'))
for m,T in months.items():
    s=Image.new('RGB',(1620,380*((len(T)+5)//6)),'white')
    for i,t in enumerate(T):s.paste(t,((i%6)*270,(i//6)*380))
    s.save(f'media/preview-{m}.jpg',quality=85)
print('gagal:',len(gagal),*gagal[:10],sep='\n')
if gagal and not months: raise SystemExit('Semua gagal. Cek secret PEXELS_API_KEY.')
