#!/usr/bin/env python3
"""독서골든벨 화면 옷 입히기(2026-12-26 재디자인). 책마다 이야기 속 물건을 입체로 만든 그림(art3d/)과 색·제목 글꼴이 다름.
  HT=<hong_teacher 저장소> python3 tools/skin.py        # 책 네 권의 src/app.html(글자·짜임)과 index.html(글자·짜임 + 모양) 둘 다. 여러 번 돌려도 안전
문제나 기능은 src/에서 고치고 build.js로 만든 뒤 이 파일을 돌릴 것. 책을 더하면 BOOK에 한 줄과 art3d/<이름>.webp."""
import base64, io, os, re, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; HT = pathlib.Path(os.environ.get('HT', R.parent / 'hong_teacher')); sys.path.insert(0, str(HT / '_build/break')); import kit
F = HT / '_build/play3d/fonts'
BOOK = {  # 폴더: (그림, 바탕, 주된 색, 글자, 옅은 색, 제목 글꼴, 첫 화면 글자색)
    '': ('manbok', '#F8E3CF', '#B8472A', '#3A2418', '#FDF6EE', 'bf', '#3A2418'),
    'caterpillar': ('caterpillar', '#DCEDC8', '#2F7A2E', '#1E3318', '#F5FAEE', 'gg', '#1E3318'),
    'seokppong': ('seokppong', '#D5E5F7', '#1F56A8', '#14243F', '#F2F7FD', 'bh', '#14243F'),
    'wrongleader': ('wrongleader', '#D3EADF', '#1F7A5A', '#17352A', '#F1F9F5', 'ps', '#17352A'),   # 잠긴 동안에는 겉 화면(lock)만
    'villainhouse': ('villainhouse', '#F6DCE8', '#8C2F63', '#3A1B2E', '#FCF4F8', 'ju', '#3A1B2E'),
    'moonlight': ('moonlight', '#332C6E', '#4A3FA8', '#25204A', '#F4F3FC', 'gb-b', '#FFFFFF'),
}
REP = [  # (예전 글, 새 글)
    ("function show(...nodes){ $app.replaceChildren(...nodes); }", "function show(...nodes){ $app.replaceChildren(...nodes.filter(Boolean)); }"), ("'⭕ ", "'"),
    ("'🙋 학생으로 참여하기'", "'학생으로 참여하기'"), ("'👩‍🏫 선생님 방 만들기'", "'선생님 방 만들기'"), ("'📖 ", "'"), ("'🎉 방 만들기'", "'방 만들기'"), ("`↩️ 이어서", "`이어서"), ("'🗑 이어서", "'이어서"), ("'📚 ", "'"),
    ("'🔊':'🔇'", "'소리 켜짐':'소리 꺼짐'"), ("'🎵':'🎵✕'", "'음악 켜짐':'음악 꺼짐'"), ("'▶ 이어서 시작':'▶ 골든벨 시작!'", "'이어서 시작':'골든벨 시작'"), ("'✏️ 정답", "'정답"), ("(revealed ? '✔' : '⏰')", "(revealed ? '정답' : '끝')"),
    ("'💡 ', q.ex", "q.ex"), ("'⏹ 지금", "'지금"), ("'🔔 정답 공개'", "'정답 공개'"), ("'🏆 ", "'"), ("'🎊 최종 결과':'다음 문제 ▶'", "'최종 결과 보기':'다음 문제'"), ("'✕ 닫기'", "'닫기'"), ("'◀ 앞'", "'앞 쪽'"), ("'뒤 ▶'", "'뒤 쪽'"), ("'⏸ 저절로 넘기기 끄기':'▶ 8초마다", "'저절로 넘기기 끄기':'8초마다"),
    ("h('div',{class:'title'},'🎊 최종 결과 🎊')", "h('div',{class:'title gb-fin'},'최종 결과')"), ("'💾 결과", "'결과"), ("'들어가기 🚀'", "'들어가기'"), ("'⏰ ", "'"), ("'들어왔어요! 🎉'", "'들어왔어요!'"), ("'제출 완료! ✅'", "'제출했어요!'"), ("'❌ 아쉬워요'", "'아쉬워요'"),
    ("  const medal = m.rank===1?'🥇':m.rank===2?'🥈':m.rank===3?'🥉':'🎉';\n", ""), ("`${medal} ${m.rank}등`", "`${m.rank}등`"), ("한 개! 😊'", "한 개!'"), ("훨훨! 🦋'", "훨훨!'"), ("파이팅! 🗳️'", "파이팅!'"), ("수고했어요 🌙'", "수고했어요'"),
    ("'① 아래 주소로 들어가요'", "'이 주소로 들어와요'"), ("'② 방 번호를 넣어요'", "'방 번호'"), ("쉬운 문제부터 (하→중→상)", "쉬운 문제부터"),
    ("{id:'tm', class:'timer'}", "{id:'tm', class:'timer'+(ph==='question'?'':' tx')}"),
    ("h('div',{class:'title', style:'font-size:44px'},'골든벨 방 만들기')", "h('div',{class:'title'},'골든벨 방 만들기')"),
    ("  show(h('div',{class:'center'},\n    Mascot(),\n    h('div',{class:'title'},'골든벨 방 만들기')", "  show(h('div',{class:'center gb-set'},\n    Mascot(),\n    h('div',{class:'title'},'골든벨 방 만들기')"),
    ("h('div',{class:'center', style:'justify-content:flex-start;padding-top:0'},\n      h('div',{class:'card pinbox'}", "h('div',{class:'center gb-lob'},\n      h('div',{class:'card pinbox'}"),
]
CSS = '''
:root{--c:{C};--bg:{BG};--ink:{INK};--soft:color-mix(in srgb,{INK} 68%,#fff);--pale:{PALE};--pink:#D43D31;--sky:#2264C4;--yellow:#B87400;--mint:#16844C;--purple:#7347B5;--line:color-mix(in srgb,{INK} 16%,transparent);--shadow:none}
body{font-family:BK,Pretendard,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;font-weight:500;letter-spacing:-.015em;background:var(--pale);word-break:keep-all;overflow-wrap:break-word;color:var(--ink)}
button,input,select{letter-spacing:inherit}:focus-visible{outline:4px solid var(--ink);outline-offset:3px}
#app{min-height:100dvh}
.title{margin:4px 0;color:var(--ink);font-size:clamp(28px,4vw,46px);font-weight:800;letter-spacing:-.035em;line-height:1.2;text-shadow:none;text-wrap:balance}
.sub{color:var(--soft);font-size:clamp(17px,1.9vw,23px);font-weight:500;text-wrap:balance;white-space:pre-line}
.muted{color:var(--soft)}
.btn{min-height:58px;padding:8px 26px;border-radius:12px;background:var(--c);color:#fff;font-size:21px;font-weight:800;box-shadow:none}.btn:hover:not(:disabled){filter:brightness(1.1)}.btn:active{transform:translateY(2px);box-shadow:none}
.btn.sky,.btn.mint,.btn.yellow,.btn.purple{background:var(--c)}.btn.white{background:none;color:var(--ink)}.btn.white:hover:not(:disabled){background:color-mix(in srgb,var(--ink) 8%,transparent);filter:none}.btn.small{min-height:44px;padding:4px 14px;font-size:16.5px;border-radius:10px}
.card{border-radius:16px;box-shadow:none}.pill{padding:0;background:none;border-radius:0;box-shadow:none;font-size:18px;font-weight:700}.pill.lv{padding:2px 9px;border-radius:7px;font-size:16px}
.lv-하{background:#16844C}.lv-중{background:#B87400}.lv-상{background:#D43D31}
.iconbtn{min-height:44px;padding:0 12px;border-radius:10px;background:none;box-shadow:none;color:var(--ink);font-size:16px;font-weight:600}.iconbtn:hover{background:color-mix(in srgb,var(--ink) 8%,transparent)}
.topbar{min-height:60px;padding:8px 26px;background:#fff}
.field{border:2px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font-weight:700;max-width:none}.field:focus{border-color:var(--c)}.err{color:#C62F27;font-weight:700}
.mascot{animation:none}.gb-mas{width:170px;aspect-ratio:1.2;background:var(--img) center/contain no-repeat}
/* 첫 화면 */
.gb-land{flex:1;display:grid;grid-template-columns:minmax(0,46fr) minmax(0,54fr);align-items:center;gap:10px;padding:30px clamp(24px,6vw,110px);background:var(--bg);color:{LINK}}
.gb-land small{display:block;font-size:clamp(18px,1.9vw,28px);font-weight:800}.gb-land h1{margin:10px 0 18px;font-family:TT,BK,sans-serif;font-weight:400;font-size:clamp(42px,6.2vw,116px);line-height:1.14;letter-spacing:-.01em;word-break:keep-all;text-wrap:balance}
.gb-land p{margin:0;font-size:clamp(18px,1.75vw,27px);line-height:1.55;text-wrap:pretty}.gb-go{display:flex;flex-wrap:wrap;gap:10px;margin:34px 0 40px}.gb-go .btn{min-height:70px;padding:0 32px;font-size:clamp(21px,1.8vw,28px)}
.gb-go .btn.t{background:none;color:inherit;box-shadow:inset 0 0 0 2px currentColor}.gb-land .cr{font-size:15px;opacity:.85}.gb-art{align-self:stretch;min-height:min(74vh,900px);background:var(--img) center/contain no-repeat}
/* 방 만들기 */
.gb-set{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1.5fr);grid-template-rows:1fr auto auto 1fr;gap:8px 50px;padding:28px clamp(24px,6vw,100px)!important;text-align:left!important}
.gb-set>.gb-mas,.gb-set>div:has(>.gb-mas){grid-area:2/1;justify-self:center}.gb-set .gb-mas{width:min(30vw,420px)}.gb-set>.title{grid-area:3/1;justify-self:center;text-align:center}
.gb-set>.card{grid-area:1/2/5/3;align-self:center;max-width:none!important;padding:30px 34px 26px}.gb-set>.row{grid-area:4/1;align-content:start;margin:16px 0 0!important}.gb-set>.row .btn.mint{min-height:66px;padding:0 44px;font-size:24px}.gb-set>.err{grid-column:1/-1}
.settings{grid-template-columns:auto minmax(0,1fr);gap:10px 24px;margin:0;font-size:18px;font-weight:600}.settings select,.settings input{min-height:48px;width:100%;padding:4px 14px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);font-size:18px;font-weight:700}.settings input[type=number]{width:110px}
.gb-set .card .row{justify-content:flex-start}.gb-set .card .btn{color:var(--c);padding-left:0}
/* 대기실 */
.gb-lob{justify-content:flex-start!important;padding:0 0 24px!important}.gb-lob .pinbox{width:100%;padding:26px clamp(24px,6vw,100px);border-radius:0;background:var(--bg);color:{LINK};gap:20px 70px;justify-content:center;text-align:left}
.gb-lob .pinbox .sub{color:inherit;font-weight:700;font-size:20px}.pin{color:inherit;font-size:clamp(84px,13vw,220px);font-weight:900;letter-spacing:.02em;font-variant-numeric:tabular-nums}.qr svg{width:clamp(190px,17vw,300px);height:auto;border-radius:12px}
.gb-lob>.sub{color:var(--ink);font-size:24px;font-weight:800}.gb-lob>.row .btn.mint{min-height:68px;padding:0 46px;font-size:26px}
.ptag{border-radius:12px;box-shadow:none;font-weight:700;padding:5px 14px 5px 6px}.ptag button{color:var(--soft);min-width:28px}
/* 문제(교실 화면) */
.qwrap{max-width:1560px;padding:18px 30px 24px;gap:14px}.qtext{padding:10px 20px;border-radius:0;background:none;font-size:clamp(30px,3.9vw,64px);font-weight:800;letter-spacing:-.03em;line-height:1.36;max-height:none;text-wrap:balance}
.timer{width:112px;height:112px;border:7px solid var(--c);background:#fff;font-size:54px;font-weight:800;font-variant-numeric:tabular-nums}.timer.tx{font-size:28px}.timer.hurry{border-color:#D43D31;color:#D43D31;animation:none}
.counter{font-size:20px;color:var(--soft)}.counter b{color:var(--ink);font-size:54px;font-weight:800;line-height:1.1}
.choices{gap:12px}.choice{border-radius:14px;box-shadow:none;font-weight:800;letter-spacing:-.025em}.choice .mark{width:54px;height:54px;border-radius:0;background:none;font-size:34px}.choice.dim{opacity:.22}
.choice.right{transform:none;outline:0;box-shadow:inset 0 0 0 7px #fff,0 0 0 7px var(--mint)}.choice .cnt{border-radius:9px;font-weight:800}.saBox{border-radius:14px;box-shadow:none}.answerBig{color:var(--mint);font-weight:900}
.chip{min-height:44px;border:1px solid var(--line);border-radius:10px;background:#fff;font-weight:700}.explain{padding:6px 0 6px 20px;border:0;border-left:6px solid var(--c);border-radius:0;background:none;text-align:left;font-size:clamp(20px,1.9vw,30px);font-weight:600;line-height:1.5}
.bottombar .btn{min-height:64px;padding:0 32px;font-size:23px}
/* 순위 */
.board{gap:0;max-width:860px}.brow{padding:10px 8px;border-radius:0;background:none;box-shadow:none;border-bottom:1px solid var(--line);font-weight:700}.brow .rk{background:none;font-size:28px;font-weight:900}.brow:first-child .rk{color:var(--c)}.brow .sc{font-weight:800;font-variant-numeric:tabular-nums}
.pod .nm{font-weight:800}.pod .blk{border-radius:10px 10px 0 0;font-weight:900}.p1 .blk{background:#D99A17}.p2 .blk{background:#7E8DA0}.p3 .blk{background:#B06A3B}
.gb-fin::before{content:"";display:block;width:min(260px,44vw);aspect-ratio:1.2;margin:0 auto;background:var(--bell) center/contain no-repeat}
.rkbtn{left:16px;right:auto}.qwrap{padding-bottom:20px}.bottombar{padding-left:130px}.rkov{background:var(--pale)}.rkov .rr{border-radius:8px;box-shadow:none;font-weight:700}.rkov .rr .rk{color:var(--c);font-weight:900}.rkov .rr.top1{background:#FBE7B0}.rkov .rr.top2{background:#E3E8EE}.rkov .rr.top3{background:#F3DCCB}
.modal{background:rgba(20,18,30,.55)}.modal .card{padding:26px 34px}.qlist{font-size:18px;line-height:1.6}.qlist li{padding:8px 0;margin:0;border-bottom:1px solid var(--line)}.toast{border-radius:10px;font-weight:700}
/* 학생 */
.sWrap{padding:14px 16px 18px}.sQ{padding:4px 2px 8px;border-radius:0;background:none;box-shadow:none;font-size:clamp(21px,5.6vw,30px);font-weight:800;letter-spacing:-.025em}.tbar{height:10px;background:var(--line);box-shadow:none}.tbar i{background:var(--c)}
.sChoices .choice{font-size:clamp(21px,5.8vw,28px)}.choice.sel{outline:5px solid var(--ink);outline-offset:-1px;transform:none}.avpick{max-width:none;width:100%;gap:8px}.avpick button{padding:6px 2px 8px;border:3px solid transparent;border-radius:12px;background:var(--pale);box-shadow:none;font-size:15px;font-weight:600}.avpick button.on{border-color:var(--c);background:#fff;font-weight:800}
.resBig{font-weight:900;letter-spacing:-.04em}.scoreline{font-weight:700}.foot{color:var(--soft)}
@media (min-width:1700px){.settings,.settings select,.settings input{font-size:24px}.settings select,.settings input{min-height:62px}.topbar .pill,.iconbtn{font-size:23px}.timer{width:150px;height:150px;font-size:74px}.timer.tx{font-size:38px}.counter{font-size:27px}.counter b{font-size:74px}.bottombar .btn{min-height:80px;font-size:30px}.gb-lob>.sub{font-size:32px}.ptag{font-size:26px}}
@media (max-width:820px){.gb-land{grid-template-columns:1fr;grid-template-rows:auto 1fr;padding:20px 22px 26px}.gb-art{order:-1;min-height:min(42vh,340px)}.gb-go{margin:22px 0 20px;flex-direction:column}.gb-go .btn{width:100%;min-height:62px}
 .gb-set{display:flex!important;padding:16px!important}.gb-set .gb-mas{width:150px}.gb-set>.card{align-self:stretch;padding:18px 16px}.settings{font-size:16.5px;gap:8px 12px}.settings select,.settings input{font-size:16px}.topbar{padding:6px 14px}.gb-lob .pinbox{padding:18px;text-align:center}.qwrap{padding:12px 14px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
'''
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def ttf(name, text):
    from fontTools import subset
    o = subset.Options(); o.flavor = 'woff2'; f = subset.load_font(str(F / f'{name}.woff2'), o); s = subset.Subsetter(o); s.populate(text=text); s.subset(f); b = io.BytesIO(); subset.save_font(f, b, o); return base64.b64encode(b.getvalue()).decode()
def js(s):
    """글자와 짜임(원본과 만든 것에 똑같이)"""
    for a, b in REP: s = s.replace(a, b)
    m = re.search(r"function landing\(\)\{\n  show\(h\('div',\{class:'center'\},.*?\n  \)\);\n\}", s, re.S)
    if m:
        t = re.search(r"class:'title pop'\},'([^']+)'", m[0])[1].replace(' 독서골든벨', ''); u = re.search(r"class:'sub'\},'([^']+)'", m[0])[1]
        s = s.replace(m[0], f"""function landing(){{
  show(h('div',{{class:'gb-land'}},
    h('div',null, h('small',null,'독서골든벨'), h('h1',null,'{t}'), h('p',null,'{u}'),
      h('div',{{class:'gb-go'}},
        h('button',{{class:'btn', onclick:()=>{{Sfx.init();Sfx.click();studentJoin();}}}},'학생으로 참여하기'),
        h('button',{{class:'btn t', onclick:()=>{{Sfx.init();Sfx.click();hostSetup();}}}},'선생님 방 만들기')),
      h('div',{{class:'cr'}}, '© 초등교사 홍지희 · ', h('a',{{href:'https://hongjihee1005.github.io/hong_teacher/copyright.html', target:'_blank', rel:'noopener', style:'color:inherit'}},'저작권 안내'))),
    h('div',{{class:'gb-art'}})));
}}""")
    s = re.sub(r"function Mascot\(\)\{[^\n]*\}", "function Mascot(){ return h('div',{class:'gb-mas'}); }", s)
    return re.sub(r'<link rel="preconnect"[^\n]*\n(?=<link)|<link href="https://fonts.googleapis.com[^\n]*\n', '', s)
def run(k):
    img, bg, c, ink, pale, tf, link = BOOK[k]; d = R / k
    p = d / 'src/app.html'
    if p.exists(): p.write_text(js(p.read_text(encoding='utf-8')), encoding='utf-8')
    p = d / 'index.html'; s = re.sub(r'<style id="gb-skin">.*?</style>\n', '', js(p.read_text(encoding='utf-8')), flags=re.S)
    left = sorted(set(re.findall('[\U0001F000-\U0001FAFF\u2705\u274C\u23F0\u2B55]', s))); title = re.search(r"h\('h1',null,'([^']+)'", s)[1]
    txt = re.sub(r'<script>(?=[^<]{0,200}(?:PeerJS|peerjs|webpack)).*?</script>', '', s, flags=re.S)
    txt = ''.join(ch for ch in txt if ord(ch) < 0x2000 or 0xAC00 <= ord(ch) <= 0xD7A3 or ch in '●▲■★♥·…‘’“”×')
    css = CSS
    for a, b in dict(C=c, BG=bg, INK=ink, PALE=pale, LINK=link).items(): css = css.replace('{' + a + '}', b)
    if k == 'moonlight': css += '.gb-land .btn:not(.t){background:#FFCF52;color:#25204A}'
    css = kit.font(txt) + f"@font-face{{font-family:TT;src:url(data:font/woff2;base64,{ttf(tf, title)}) format('woff2')}}:root{{--img:url(data:image/webp;base64,{b64(R / 'art3d' / (img + '.webp'))});--bell:url(data:image/webp;base64,{b64(R / 'art3d/bell.webp')})}}" + css
    s = s.replace('</head>', '<style id="gb-skin">' + css + '</style>\n</head>', 1); p.write_text(s, encoding='utf-8'); return f'{k or "manbok"} {len(s) // 1024}KB 남은 이모지 {left}'
def lock():
    """비밀번호로 잠긴 책(wrongleader)의 겉 화면만. 안의 내용은 열 때 새로 만든 뒤 이 파일로 옷을 입힐 것"""
    p = R / 'wrongleader/index.html'; s = p.read_text(encoding='utf-8'); s = re.sub(r'<style id="gb-skin">.*?</style>', '', s, flags=re.S)
    txt = re.sub(r'<script>.*?</script>|<style>.*?</style>', '', s, flags=re.S) + '확인하고 있어요…비밀번호가 맞지 않아요.'
    css = kit.font(txt) + f"@font-face{{font-family:TT;src:url(data:font/woff2;base64,{ttf('ps', '잘못 뽑은 반장')}) format('woff2')}}" + """
body{background:#D3EADF;color:#17352A;font:500 18px/1.6 BK,Pretendard,'Malgun Gothic',sans-serif;letter-spacing:-.015em;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);align-items:center;gap:20px;padding:30px clamp(24px,7vw,120px);text-align:left}
body::after{content:"";height:min(76vh,860px);background:url(data:image/webp;base64,IMG) center/contain no-repeat}
form{padding:0;max-width:460px;background:none;border-radius:0;box-shadow:none}h1{margin:0 0 12px;font:400 clamp(40px,5.4vw,96px)/1.15 TT,BK,sans-serif;color:#17352A}p{font-size:21px;margin:0 0 26px}label{font-weight:700}
input{border:2px solid #17352A40;border-radius:12px;text-align:left;font-weight:700}input:focus{outline:4px solid #17352A;outline-offset:2px}button{min-height:62px;border-radius:12px;background:#1F7A5A;font-weight:800;font-size:22px}#m{font-weight:700}
@media (max-width:820px){body{grid-template-columns:1fr;grid-template-rows:auto auto;padding:20px 22px;align-content:center}body::after{order:-1;height:min(36vh,300px)}}""".replace('IMG', b64(R / 'art3d/wrongleader.webp'))
    p.write_text(s.replace('</head>', '<style id="gb-skin">' + css + '</style></head>', 1), encoding='utf-8'); return '잠긴 책 겉 화면'
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: f = ex.submit(lock) if 'function landing' not in (R / 'wrongleader/index.html').read_text(encoding='utf-8') else None; print('\n'.join(ex.map(run, [k for k in BOOK if 'function landing' in (R / k / 'index.html').read_text(encoding='utf-8')]))); print(f.result() if f else '')
