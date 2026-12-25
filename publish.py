import os,json,time,requests
M=json.load(open('site/manifest.json'));base=os.environ['BASE_URL'].rstrip('/')+f"/{M['date']}/"
UID,TOK=os.environ['IG_USER_ID'],os.environ['IG_TOKEN']
log=json.load(open('log.json')) if os.path.exists('log.json') else {}
done=log.setdefault(M['date'],{})
def call(method,path,**kw):
    kw['access_token']=TOK
    j=requests.request(method,'https://graph.facebook.com/v27.0/'+path,timeout=90,**{'params' if method=='GET' else 'data':kw}).json()
    if 'error' in j: raise RuntimeError(j['error'].get('message'))
    return j
def container(**kw):
    i=call('POST',f'{UID}/media',**kw)['id']
    for _ in range(40):
        s=call('GET',i,fields='status_code')['status_code']
        if s=='FINISHED':return i
        if s in('ERROR','EXPIRED'):raise RuntimeError(f'container {s}')
        time.sleep(8)
    raise RuntimeError('container timeout')
def publish(key,i):
    done[key]=call('POST',f'{UID}/media_publish',creation_id=i)['id'];json.dump(log,open('log.json','w'),indent=1);print(key,'ok')
try:
    last=M['files'][-1]
    for _ in range(30):
        if requests.head(base+last,timeout=30).status_code==200 and requests.head(base+'story.mp4',timeout=30).status_code==200:break
        time.sleep(10)
    cap,F=M['caption'],M['files']
    if 'feed' not in done:
        if M['kind']=='reels':c=container(media_type='REELS',video_url=base+F[0],cover_url=base+'cover.jpg',caption=cap)
        elif len(F)>1:
            kids=[container(image_url=base+f,is_carousel_item='true') for f in F]
            c=container(media_type='CAROUSEL',children=','.join(kids),caption=cap)
        else:c=container(image_url=base+F[0],caption=cap)
        publish('feed',c)
    if 'story' not in done:publish('story',container(media_type='STORIES',video_url=base+'story.mp4'))
except Exception as e:
    msg=f"Posting {M['date']} gagal: {e}".replace(TOK,'***')
    t,c=os.getenv('TELEGRAM_TOKEN'),os.getenv('TELEGRAM_CHAT_ID')
    if t and c:requests.post(f'https://api.telegram.org/bot{t}/sendMessage',data={'chat_id':c,'text':msg},timeout=30)
    raise SystemExit(msg)
