import importlib.util,tempfile,subprocess,pathlib,threading,urllib.request,json
p=pathlib.Path(__file__).resolve().with_name('server.py')
s=importlib.util.spec_from_file_location('editor',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.DEVNULL,text=True).strip()
with tempfile.TemporaryDirectory() as tmp:
 t=pathlib.Path(tmp);remote=t/'remote';repo=t/'repo'
 subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
 subprocess.run(['git','clone',str(remote),str(repo)],check=True,capture_output=True)
 git(repo,'config','user.name','Test');git(repo,'config','user.email','test@example.invalid')
 (repo/'config').mkdir();f=repo/'config/test.keymap';f.write_text('before')
 git(repo,'add','.');git(repo,'commit','-m','initial');git(repo,'push','-u','origin','HEAD')
 m.ROOT=repo
 f.write_text('after');m.action({'action':'push','message':'test edit'})
 assert git(repo,'status','--porcelain')==''
 assert git(repo,'rev-parse','HEAD')==git(repo,'rev-parse','@{u}')
 f.write_text('unsaved')
 try:m.action({'action':'pull'});raise AssertionError('dirty pull accepted')
 except ValueError:pass
 git(repo,'checkout','--','config')
 (repo/'private.txt').write_text('private');git(repo,'add','private.txt')
 try:m.action({'action':'push','message':'bad'});raise AssertionError('unrelated stage accepted')
 except ValueError:pass
 server=m.ThreadingHTTPServer(('127.0.0.1',0),m.partial(m.Handler,directory=str(m.WEB)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 base='http://127.0.0.1:'+str(server.server_port)
 assert b'iframe' in urllib.request.urlopen(base).read()
 try:urllib.request.urlopen(base+'/.git/config');raise AssertionError('git exposed')
 except urllib.error.HTTPError as e:assert e.code==404
 req=urllib.request.Request(base+'/api',data=b'{"action":"status"}',headers={'Origin':base,'X-Session':m.TOKEN,'Content-Type':'application/json'})
 assert json.load(urllib.request.urlopen(req))['branch']
 try:urllib.request.urlopen(urllib.request.Request(base+'/api',data=b'{}'));raise AssertionError('no token accepted')
 except urllib.error.HTTPError as e:assert e.code==403
 server.shutdown();server.server_close()
 print('PASS: config commit/push, dirty-pull guard, staged-file guard, HTTP UI/status, private path guard, session guard')
