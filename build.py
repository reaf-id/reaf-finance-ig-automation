import glob,hashlib,os,json,shutil,wave,subprocess,datetime as dt
import numpy as np
from playwright.sync_api import sync_playwright
exec(open('week.py').read()); exec(open('bank.py').read())
W=[(k,S,C7[i]) for i,(k,S,c) in enumerate(W)]
for k,h,p,m,c in X:
    W.append((k,[[h,p,m]] if k=='single' else [[h,"Tonton sebentar.",None],[p,"",m],["Reaf Finance\nSolution","Link di bio.","hero"]],c))
today=dt.date.fromisoformat(os.getenv('DATE')) if os.getenv('DATE') else dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()
n=(today-dt.date(2027,1,1)).days
kind,S,body=W[n%len(W)]
exec(open('year.py').read());START=dt.date(2026,12,28);hue=0
if today>=START: kind,S,body,hue=plan((today-START).days)
o=f'site/{today}';shutil.rmtree('site',ignore_errors=True);os.makedirs(o)
shutil.copytree('img','site/img',dirs_exist_ok=True)
def music(path,sec,seed):
    sr=44100;t=np.arange(int(sr*sec))/sr;a=np.zeros_like(t)
    root=[220,196,247,262][seed%4];beat=60/[88,96,104][seed%3];prog=[(0,4,7),(-3,0,4),(-7,-3,0),(-5,-1,2)]
    f=lambda s:root*2**(s/12)
    def add(at,fq,dur,vol,decay):
        s=int(at*sr);m=min(int(dur*sr),len(a)-s)
        if m<=0:return
        x=np.arange(m)/sr;env=np.minimum(1,x/.015)*np.exp(-x*decay)*np.minimum(1,(m/sr-x)/.05)
        a[s:s+m]+=vol*env*(np.sin(2*np.pi*fq*x)+.2*np.sin(4*np.pi*fq*x))
    for b in range(int(sec/beat)+1):
        ch=prog[(b//4)%4]
        if b%4==0:
            for s in ch:add(b*beat,f(s)/2,beat*4,.11,.35)
        add(b*beat,62,.22,.3,18)
        for k in (0,1):add(b*beat+k*beat/2,f(ch[(b*2+k+seed)%3]+12),.45,.1,8)
    a*=np.minimum(1,t/.3)*np.minimum(1,(sec-t)/1.2);a*=.7/np.abs(a).max()
    with wave.open(path,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);pg=b.new_page(viewport={'width':1080,'height':1350});pg.goto('file://'+os.path.abspath('template.html'))
    def shot(d,H,t=None,path=None):
        pg.set_viewport_size({'width':1080,'height':H});pg.evaluate('([d,t])=>draw(d,t)',[dict(d,H=H),t])
        return pg.screenshot(type='jpeg',quality=92,**({'path':path} if path else {}))
    def video(D,sec,out):
        music('a.wav',sec,n)
        ff=subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -vcodec mjpeg -r 30 -i - -i a.wav -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p -c:a aac -b:a 128k -ar 44100 -shortest -movflags +faststart {out}'.split(),stdin=subprocess.PIPE)
        for i in range(sec*30):
            j=min(i//120,len(D)-1);ff.stdin.write(shot(D[j],1920,i/30 if len(D)>1 else min(i/30,3.9)))
        ff.stdin.close();assert ff.wait()==0
    D=[dict(hue=hue,h=h,p=x,img=m,dk=(j==0 or (kind=='reels' and j==2)),n=f'{j+1}/{len(S)}' if kind=='carousel' else '') for j,(h,x,m) in enumerate(S)]
    files=[]
    pj=f'media/{today}.jpg';clip=f'media/{today}.mp4';demos=sorted(glob.glob('media/demo-*.mp4'));top=False
    if not os.path.exists(clip):
        clip=None
        if kind=='reels' and today.weekday()==4 and 0<=n//7<len(demos): clip,top=demos[n//7],True   # tiap demo sekali saja
    if not clip and today>=START and today.weekday() in(1,4):   # klip sendiri di media/klip, tiap file sekali
        LG=json.load(open('log.json')) if os.path.exists('log.json') else {}
        K={hashlib.md5(open(f,'rb').read()).hexdigest():f for f in sorted(glob.glob('media/klip/*')) if f.lower().endswith(('.mp4','.mov'))}
        c=LG.get(str(today),{}).get('clip')
        if c not in K:c=next((x for x in K if x not in {v.get('clip') for v in LG.values()}),None)
        if c:
            clip=K[c];LG.setdefault(str(today),{})['clip']=c;json.dump(LG,open('log.json','w'),indent=1)
    if os.path.exists(pj): D[0]['photo']=pj
    if clip:
        kind='reels';files=['reels.mp4']
        pg.set_viewport_size({'width':1080,'height':1920});pg.evaluate('d=>draw(d,null)',dict(D[0],H=1920,ov=True,top=top,photo=None,p='' if top else D[0]['p']))
        pg.screenshot(path='ov.png',omit_background=True);music('a.wav',12,n)
        subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','-1','-i',clip,'-i','ov.png','-i','a.wav','-filter_complex','[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30[v];[v][1:v]overlay[o]','-map','[o]','-map','2:a','-t','12','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',o+'/reels.mp4'],check=True)
        subprocess.run(['ffmpeg','-v','error','-y','-ss','2','-i',o+'/reels.mp4','-frames:v','1',o+'/cover.jpg'],check=True)
    elif kind=='reels':
        video(D,12,o+'/reels.mp4');shot(D[0],1920,path=o+'/cover.jpg');files=['reels.mp4']
    else:
        for j,d in enumerate(D):
            files.append(f'{j+1}.jpg');shot(d,1350,path=f'{o}/{j+1}.jpg')
    video([dict(D[0],n='',p='Cek postingan terbaru.')],8,o+'/story.mp4');b.close()
credit=json.load(open('media/credits.json')).get(str(today),'') if os.path.exists('media/credits.json') else ''
caption=body+"\n\nCatat keuanganmu di Reaf Finance. Link di bio.\n\n#reaffinance #catatkeuangan #keuanganpribadi "+['#aturuang','#tipskeuangan','#menabung'][n%3]
caption+=('\n'+credit) if credit else ''
json.dump(dict(date=str(today),kind=kind,files=files,caption=caption),open('site/manifest.json','w'),ensure_ascii=False,indent=1)
print(today,kind,files)
