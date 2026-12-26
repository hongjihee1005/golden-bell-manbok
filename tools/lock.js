// 골든벨 한 권을 비밀번호로 잠근 index.html로 바꿈(AES-GCM, 열쇠는 PBKDF2로 만듦)
// 사용: LOCKPW=비밀번호 node tools/lock.js <원래 index.html> <잠근 index.html> "<책 제목>"
// 비밀번호는 저장소에 적지 않음. 열 때는 원래 index.html로 바꾸면 됨.
const fs = require('fs'), { webcrypto: { subtle }, randomBytes } = require('crypto');
const [, , src, out, title] = process.argv, pw = process.env.LOCKPW;
if (!src || !out || !title || !pw) { console.error('LOCKPW, 원래 파일, 결과 파일, 책 제목이 필요해요'); process.exit(1); }
const ITER = 600000;
(async () => {
  const salt = randomBytes(16), iv = randomBytes(12);
  const base = await subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
  const key = await subtle.deriveKey({ name: 'PBKDF2', salt, iterations: ITER, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt']);
  const data = Buffer.from(await subtle.encrypt({ name: 'AES-GCM', iv }, key, fs.readFileSync(src)));
  const D = JSON.stringify({ s: salt.toString('base64'), i: iv.toString('base64'), n: ITER, d: data.toString('base64') });
  fs.writeFileSync(out, `<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>${title} 독서골든벨 (준비 중)</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px;background:linear-gradient(160deg,#e9f7f1,#fff1e0);color:#25382f;font-family:Pretendard,"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;word-break:keep-all;text-align:center}
form{background:#fff;border-radius:22px;padding:32px 26px;width:100%;max-width:420px;box-shadow:0 10px 30px rgba(31,122,90,.15)}
h1{font-size:28px;margin:0 0 6px;color:#1f7a5a}
p{font-size:18px;line-height:1.6;margin:0 0 18px}
label{display:block;font-size:16px;margin-bottom:6px}
input{width:100%;font:inherit;font-size:22px;text-align:center;padding:12px;border:2px solid #9fdcc0;border-radius:12px;color:inherit;background:#fff}
button{width:100%;margin-top:12px;font:inherit;font-size:20px;font-weight:700;padding:13px;border:0;border-radius:12px;background:#1f7a5a;color:#fff;cursor:pointer}
button:disabled{opacity:.6}
#m{min-height:1.6em;margin:12px 0 0;font-size:16px;color:#b23a1c}
</style></head><body>
<form id="f"><h1>${title}</h1><p>아직 준비 중이에요.<br>선생님이 열어 주시면 만나요!</p>
<label for="p">비밀번호</label><input id="p" type="password" autocomplete="off"><button id="b">열기</button><div id="m" role="status"></div><p style="font-size:14px;margin:10px 0 0">© 초등교사 홍지희 · <a href="https://hongjihee1005.github.io/hong_teacher/copyright.html" target="_blank" rel="noopener" style="color:inherit">저작권 안내</a></p></form>
<script>
(function(){
  var D=${D}, K='gblock:'+location.pathname, $=function(i){return document.getElementById(i)};
  function b(s){return Uint8Array.from(atob(s),function(c){return c.charCodeAt(0)})}
  async function open_(pw){
    var k=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
    k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(D.s),iterations:D.n,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
    var h=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:b(D.i)},k,b(D.d)));
    try{sessionStorage.setItem(K,pw)}catch(e){}   // 새로고침하면 다시 묻지 않게(이 탭에서만)
    document.open();document.write(h);document.close();
  }
  async function go(pw,quiet){
    $('b').disabled=true;$('m').textContent=quiet?'':'확인하고 있어요…';
    try{await open_(pw)}catch(e){$('b').disabled=false;$('m').textContent=quiet?'':'비밀번호가 맞지 않아요.';$('p').select();try{sessionStorage.removeItem(K)}catch(x){}}
  }
  $('f').addEventListener('submit',function(e){e.preventDefault();var v=$('p').value.trim();if(v)go(v)});
  var s=null;try{s=sessionStorage.getItem(K)}catch(e){}
  if(s)go(s,true);else $('p').focus();
})();
</script></body></html>
`);
  console.log('잠금 완료', fs.statSync(out).size);
})();
