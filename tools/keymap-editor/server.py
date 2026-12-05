#!/usr/bin/env python3
"""Loopback-only graphical keymap editor and Git controls. Python 3 stdlib."""
import json, secrets, subprocess, threading, webbrowser
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
ROOT = Path(__file__).resolve().parents[2]
WEB = Path(__file__).resolve().parent
TOKEN = secrets.token_urlsafe(32)
LOCK = threading.Lock()
def git(*args):
    p = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True,
        timeout=90, env=__import__('os').environ | {'GIT_TERMINAL_PROMPT':'0'})
    if p.returncode: raise ValueError('Git 操作失敗；請在終端機檢查登入、權限或分支狀態。')
    return p.stdout.strip()
def status():
    return {'branch':git('branch','--show-current'), 'status':git('status','--short'),
      'diff':git('diff','HEAD','--','config'), 'repo':str(ROOT),
      'files':[str(f.relative_to(ROOT)) for f in (ROOT/'config').rglob('*.keymap')]}
def action(data):
    op=data.get('action')
    if op=='status': return status()
    if op=='pull':
        if git('status','--porcelain'): raise ValueError('工作目錄有未提交內容，請先處理後再更新。')
        git('pull','--ff-only'); return status()
    if op=='push':
        # Refuse unrelated staged content; commit only keymap/config edits.
        staged=git('diff','--cached','--name-only').splitlines()
        if any(not x.startswith('config/') for x in staged):
            raise ValueError('暫存區含其他檔案，請先在終端機處理。')
        msg=data.get('message','').strip()
        if not msg or len(msg)>200: raise ValueError('請填寫 1–200 字的提交說明。')
        # Fetch before committing; a diverged remote must never be overwritten.
        git('fetch','origin')
        branch=git('branch','--show-current')
        if not branch: raise ValueError('請先切換到具名分支。')
        remote=git('for-each-ref','--format=%(refname)','refs/remotes/origin/'+branch)
        if remote:
            git('merge-base','--is-ancestor','origin/'+branch,'HEAD')
        git('add','--','config')
        if git('diff','--cached','--name-only'): git('commit','-m',msg)
        git('push','--set-upstream','origin','HEAD:refs/heads/'+branch)
        return status()
    raise ValueError('不支援的操作。')
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def valid_host(self):
        return self.headers.get('Host') == '127.0.0.1:'+str(self.server.server_port)
    def reply(self,code,data):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self.valid_host(): return self.reply(403,{'error':'僅供本機存取。'})
        if self.path=='/session': return self.reply(200,{'token':TOKEN})
        # Serve only bundled web files, never repository credentials or .git.
        if self.path=='/': self.path='/dashboard.html'
        if not (self.path.startswith('/site/') or self.path in ['/dashboard.html','/dashboard.js']):
            return self.reply(404,{'error':'找不到頁面。'})
        return super().do_GET()
    def do_POST(self):
        origin='http://127.0.0.1:'+str(self.server.server_port)
        if not self.valid_host() or self.headers.get('Origin')!=origin or self.headers.get('X-Session')!=TOKEN:
            return self.reply(403,{'error':'請由本機編輯器操作。'})
        if self.path!='/api': return self.reply(404,{'error':'找不到操作。'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<4096: raise ValueError('請求大小不正確。')
            data=json.loads(self.rfile.read(length))
            with LOCK: result=action(data)
            self.reply(200,result)
        except (ValueError,subprocess.TimeoutExpired,json.JSONDecodeError) as e:
            self.reply(400,{'error':str(e) if isinstance(e,ValueError) else '操作逾時，請檢查 Git 狀態。'})
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(WEB)))
    url='http://127.0.0.1:'+str(server.server_port)
    print('開啟 '+url,flush=True); webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
