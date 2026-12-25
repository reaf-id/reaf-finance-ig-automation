import os,requests,subprocess
j=requests.get('https://graph.instagram.com/refresh_access_token',params={'grant_type':'ig_refresh_token','access_token':os.environ['IG_TOKEN']},timeout=60).json()
if 'access_token' not in j: raise SystemExit('refresh token gagal')
print('::add-mask::'+j['access_token'])
subprocess.run(['gh','secret','set','IG_TOKEN'],input=j['access_token'],text=True,check=True)
