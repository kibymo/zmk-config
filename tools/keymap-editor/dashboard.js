let token; const $=id=>document.getElementById(id);
async function run(action){
 const buttons=[...document.querySelectorAll('button')]; buttons.forEach(b=>b.disabled=true);
 $('notice').textContent='處理中…';
 try {
  if(!token) token=(await (await fetch('/session')).json()).token;
  const res=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json','X-Session':token},body:JSON.stringify({action,message:$('message').value})});
  const data=await res.json();if(!res.ok)throw Error(data.error);
  $('branch').textContent='分支：'+data.branch;
  $('files').textContent='配置檔：'+data.files.join('、');
  $('detail').textContent=data.repo+'\n'+data.status+'\n'+data.diff;
  $('notice').textContent=action==='push'?'推送完成，請到 GitHub Actions 查看編譯。':action==='pull'?'更新完成。若已開啟檔案，請重新載入編輯器。':'狀態已更新。';
 }catch(e){$('notice').textContent=e.message}finally{buttons.forEach(b=>b.disabled=false)}
}
$('refresh').onclick=()=>run('status');
$('pull').onclick=()=>{if(confirm('請先儲存編輯器內容。更新後要重新載入檔案，繼續？'))run('pull')};
$('push').onclick=()=>{if(confirm('將提交已儲存的 config 變更並推送到畫面顯示的分支，繼續？'))run('push')};
run('status');
