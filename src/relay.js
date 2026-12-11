// ===================== 예비 연결: 중계 서버(MQTT over WebSocket) =====================
// 학교 네트워크에서 기기끼리 직접 연결(WebRTC)이 막히면 공개 중계 서버로 메시지를 주고받아요.
// 메시지는 방 번호로 만든 열쇠로 암호화해서 보내요.
const RELAY_URLS = params.get('relay') ? [params.get('relay')] : ['wss://broker.emqx.io:8084/mqtt','wss://broker.hivemq.com:8884/mqtt'];
const TOPIC = pin => 'mbtteok-gb-v1/' + pin;
const enc8 = new TextEncoder(), dec8 = new TextDecoder();
async function roomKey(pin){
  const base = await crypto.subtle.importKey('raw', enc8.encode('mbtteok:'+pin), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2', salt:enc8.encode('mbtteok-golden-bell'), iterations:2000, hash:'SHA-256'}, base, {name:'AES-GCM', length:128}, false, ['encrypt','decrypt']);
}
async function sealMsg(key, obj){
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM', iv}, key, enc8.encode(JSON.stringify(obj))));
  const out = new Uint8Array(12+ct.length); out.set(iv); out.set(ct,12); return out;
}
async function openMsg(key, bytes){
  const pt = await crypto.subtle.decrypt({name:'AES-GCM', iv:bytes.slice(0,12)}, key, bytes.slice(12));
  return JSON.parse(dec8.decode(pt));
}
class MiniMqtt {
  constructor(url){ this.url=url; this.subs=[]; this.onmsg=null; this.onclose=null; this.ready=false; this.buf=new Uint8Array(0); this.pid=1; }
  static str(s){ const b=enc8.encode(s); const o=new Uint8Array(2+b.length); o[0]=b.length>>8; o[1]=b.length&255; o.set(b,2); return o; }
  static pkt(type, body){
    const len=[]; let n=body.length; do{ let d=n%128; n=Math.floor(n/128); if(n>0) d|=128; len.push(d);}while(n>0);
    const o=new Uint8Array(1+len.length+body.length); o[0]=type; o.set(len,1); o.set(body,1+len.length); return o;
  }
  static cat(...a){ const n=a.reduce((s,x)=>s+x.length,0); const o=new Uint8Array(n); let i=0; a.forEach(x=>{o.set(x,i); i+=x.length;}); return o; }
  connect(timeoutMs=6000){
    return new Promise((resolve,reject)=>{
      let ws; try{ ws=new WebSocket(this.url,['mqtt']); }catch(e){ return reject(e); }
      ws.binaryType='arraybuffer'; this.ws=ws;
      const to=setTimeout(()=>{ try{ws.close();}catch(e){} reject(new Error('timeout')); }, timeoutMs);
      ws.onopen=()=>{
        const cid='gb'+Math.random().toString(36).slice(2,12);
        const vh=MiniMqtt.cat(MiniMqtt.str('MQTT'), new Uint8Array([4,2,0,60]), MiniMqtt.str(cid));
        ws.send(MiniMqtt.pkt(0x10, vh));
      };
      ws.onmessage=ev=>{
        this.buf=MiniMqtt.cat(this.buf,new Uint8Array(ev.data));
        while(this.buf.length>=2){
          let mul=1, len=0, i=1, b;
          do{ if(i>=this.buf.length) return; b=this.buf[i++]; len+=(b&127)*mul; mul*=128; }while(b&128);
          if(this.buf.length<i+len) return;
          const type=this.buf[0]>>4, body=this.buf.slice(i,i+len); this.buf=this.buf.slice(i+len);
          if(type===2){ clearTimeout(to); this.ready=true; this.subs.forEach(t=>this._sub(t)); this.ping=setInterval(()=>{ try{ws.send(new Uint8Array([0xC0,0]));}catch(e){} },30000); resolve(this); }
          else if(type===3){ const tl=(body[0]<<8)|body[1]; const topic=dec8.decode(body.slice(2,2+tl)); const qos=(this.buf && 0); const payload=body.slice(2+tl); if(this.onmsg) this.onmsg(topic,payload); }
        }
      };
      ws.onerror=()=>{};
      ws.onclose=()=>{ clearTimeout(to); clearInterval(this.ping); const was=this.ready; this.ready=false; if(!was) reject(new Error('closed')); else if(this.onclose) this.onclose(); };
    });
  }
  _sub(t){ const id=this.pid++; this.ws.send(MiniMqtt.pkt(0x82, MiniMqtt.cat(new Uint8Array([id>>8,id&255]), MiniMqtt.str(t), new Uint8Array([0])))); }
  subscribe(t){ this.subs.push(t); if(this.ready) this._sub(t); }
  publish(t, bytes){ if(!this.ready) return false; try{ this.ws.send(MiniMqtt.pkt(0x30, MiniMqtt.cat(MiniMqtt.str(t), bytes))); return true; }catch(e){ return false; } }
  close(){ this.onclose=null; try{ this.ws.close(); }catch(e){} }
}

// 교사: 모든 중계 서버에 귀 기울이기
const HostRelay = {
  clients:[], key:null, vconns:new Map(), chain:Promise.resolve(), watch:null,
  async start(pin){
    this.stop();
    this.key = await roomKey(pin);
    const up = TOPIC(pin)+'/up';
    RELAY_URLS.forEach(url=>{
      const open = ()=>{
        const c = new MiniMqtt(url); c.subscribe(up);
        c.onmsg = (topic, bytes)=>{ this.chain = this.chain.then(()=>openMsg(this.key, bytes)).then(m=>this.onUp(c, pin, m)).catch(()=>{}); };
        c.onclose = ()=>{ this.clients=this.clients.filter(x=>x!==c); setTimeout(open, 3000); };
        c.connect().then(()=>this.clients.push(c)).catch(()=>setTimeout(open, 8000));
      };
      open();
    });
    this.watch = setInterval(()=>{ const now=Date.now(); this.vconns.forEach(v=>{ if(v.open && now-v.seen>15000){ v.open=false; this.vconns.delete(v._sid); hostOnClose(v); } }); }, 3000);
  },
  stop(){ this.clients.forEach(c=>c.close()); this.clients=[]; clearInterval(this.watch); },
  onUp(client, pin, m){
    if (!m || typeof m!=='object' || !m.sid) return;
    const sid = String(m.sid).slice(0,40);
    let v = this.vconns.get(sid);
    if (!v || v.client!==client || !v.open){
      let chain = Promise.resolve();
      v = { _sid:sid, open:true, via:'relay', client, seen:Date.now(),
        send:(obj)=>{ chain = chain.then(()=>sealMsg(this.key, obj)).then(b=>client.publish(TOPIC(pin)+'/d/'+sid, b)).catch(()=>{}); },
        close:()=>{ v.open=false; this.vconns.delete(sid); } };
      this.vconns.set(sid, v);
    }
    v.seen = Date.now();
    if (m.type==='ping') return;
    hostOnData(v, m);
  },
};
