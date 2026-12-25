# -*- coding: utf-8 -*-
"""특강모아 사이트 생성기.  실행: python3 generate.py   (공유 이미지까지: node content/og.js)
글은 content/ 안의 파일에서, 모양은 css/style.css, 움직임은 js/site.js에서 고칩니다."""
import os,sys,re,json,html,datetime,hashlib
ROOT=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(ROOT,'content'))
from data import *
import pages as T
SITE='https://teukang-moa.vercel.app'; UPDATED='2026-12-25'; UPD='2026년 12월 25일'
MAIL='yjw2172@naver.com'; NAVER='3152044e9f40db34799a36adbe4da6b0a9d4c43c'; PUB='ca-pub-2557338953436433'
OLD=json.load(open(os.path.join(ROOT,'content/titles.json'),encoding='utf-8'))   # 기존 제목은 바꾸지 않습니다
e=lambda s:html.escape(str(s),quote=True)
def ver(f): return hashlib.md5(open(os.path.join(ROOT,f),'rb').read()).hexdigest()[:8]
SITEMAP=[]; OG=[]

ICON={
'culture':'<path d="M5 8h14l-1 12H6zM9 8V6a3 3 0 0 1 6 0v2"/>','public':'<path d="M12 6C10 4 6 4 3 5v14c3-1 7-1 9 1 2-2 6-2 9-1V5c-3-1-7-1-9 1zm0 0v14"/>',
'business':'<path d="M3 8h18v11H3zM9 8V5h6v3M3 13h18"/>','salon':'<path d="M4 5h16v11h-8l-5 4v-4H4zM8 9h8M8 12h5"/>','oneday':'<path d="M14 4l6 6L9 21H3v-6zM12 6l6 6"/>',
'search':'<circle cx="11" cy="11" r="6"/><path d="M16 16l5 5"/>','moon':'<path d="M20 14A8 8 0 0 1 10 4a8 8 0 1 0 10 10z"/>','heart':'<path d="M12 20S4 15 4 9a4 4 0 0 1 8-1 4 4 0 0 1 8 1c0 6-8 11-8 11z"/>','menu':'<path d="M4 7h16M4 12h16M4 17h16"/>'}
def ic(n,c='ic'): return f'<svg class="{c}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'

def inl(s):
    s=e(s)
    def a(m):
        t,u=m[1],m[2]
        return f'<a href="{u}">{t}</a>' if u.startswith(('/','mailto:')) else f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
    s=re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',a,s)
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
def md(t):
    out=[]; cur=None
    def close():
        nonlocal cur
        if cur: out.append(f'</{cur}>'); cur=None
    n=0
    for l in t.split('\n'):
        l=l.strip()
        if not l: close(); continue
        m=re.match(r'(- |\d+\. )',l)
        if m:
            k='ul' if m[1]=='- ' else 'ol'
            if cur!=k: close(); out.append(f'<{k}>'); cur=k
            out.append(f'<li>{inl(l[len(m[1]):])}</li>'); continue
        close()
        if l.startswith('## '): n+=1; out.append(f'<h2 id="s{n}">{inl(l[3:])}</h2>')
        else: out.append(f'<p>{inl(l)}</p>')
    close(); return '\n'.join(out)
plain=lambda t:re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t)).strip()
def table(head,rows,cls=''):
    h=''.join(f'<th scope="col">{x}</th>' for x in head)
    b=''.join('<tr>'+''.join(f'<td data-l="{e(plain(head[i]))}">{c}</td>' for i,c in enumerate(r))+'</tr>' for r in rows)
    return f'<div class="table-wrap"><table class="data-table {cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def dk(d):
    x=datetime.date.fromisoformat(d); return f'{x.month}월 {x.day}일({"월화수목금토일"[x.weekday()]})'
href=lambda p:f'/platform/{p["id"]}.html'
def short(p): return re.sub(r' \(.*\)','',p['name'])

def card(p):
    c=p['cat']; fee=dict(free='무료',mix='무료+유료',paid='유료')[p['fee']]
    if p['end']: chips='<span class="chip warn">운영 종료</span>'
    else: chips=f'<span class="chip fee-{p["fee"]}">{fee}</span><span class="chip">{e(p["regl"])}</span><span class="chip">{e(p["cyc"])}</span>'
    btn='' if p['end'] else f'<button type="button" class="mini" data-save="{p["id"]}" aria-pressed="false">{ic("heart")}<span>찜</span></button><button type="button" class="mini" data-cmp="{p["id"]}" aria-pressed="false"><span>비교 담기</span></button>'
    return f'''<article class="ticket c-{c}{' ended' if p['end'] else ''}" data-card="{p['id']}" data-fee="{p['fee']}" data-reg="{' '.join(p['reg'])}" data-day="{' '.join(p['day'])}" data-who="{' '.join(p['who'])}">
<div class="tk-side">{ic(c)}<span>{CATS[c][1]}</span></div><div class="tk-body"><div class="tk-no">No. {p['num']}</div><h3><a href="{href(p)}">{e(p['name'])}</a></h3><p>{e(p['tag'])}</p><div class="meta">{chips}</div><div class="tk-act">{btn}</div></div></article>'''
def cards(ps): return '<div class="card-grid">'+''.join(card(p) for p in ps)+'</div>'
def faq(q,title='자주 묻는 질문'):
    return f'<section class="faq"><h2 id="faq">{title}</h2>'+''.join(f'<div class="faq-item"><h3>{e(a)}</h3><p>{inl(b)}</p></div>' for a,b in q)+'</section>'
def ldfaq(q): return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":a,"acceptedAnswer":{"@type":"Answer","text":plain(inl(b))}} for a,b in q]}
def crumbs(items): 
    return '<nav class="crumbs" aria-label="현재 위치">'+'<span class="sep">/</span>'.join(f'<a href="{u}">{e(n)}</a>' if u else f'<span>{e(n)}</span>' for n,u in items)+'</nav>'
def ldcr(items,path): return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+(u or path)} for i,(n,u) in enumerate(items)]}

NAV=''.join(f'<a href="/category/{k}.html">{n}</a>' for k,n in [('culture','문화센터'),('public','도서관·공공'),('business','직무 특강'),('salon','북토크'),('oneday','원데이')])
MORE=[('찾기',[('/find.html','5문항 추천'),('/situations.html','상황별로 찾기'),('/regions.html','지역별 안내'),('/free.html','무료 강연'),('/calendar.html','접수 달력')]),('정하기',[('/compare.html','비교함'),('/vs.html','1:1 비교'),('/calc.html','비용 계산기'),('/checklist.html','준비물 체크리스트'),('/notes.html','찜·수강 노트')]),('배우기',[('/start.html','처음 오셨나요'),('/guides.html','가이드 글'),('/glossary.html','용어 풀이'),('/about.html','사이트 소개')])]
MENU=''.join(f'<div><b>{t}</b>'+''.join(f'<a href="{u}">{n}</a>' for u,n in l)+'</div>' for t,l in MORE)
HEADJS="(function(){var d=document.documentElement,s={getItem:function(){return null}};try{s=localStorage}catch(x){}var g=function(k){try{return s.getItem(k)}catch(x){return null}};var t=g('teukgangmoa.theme')||(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');d.setAttribute('data-theme',t);if(g('teukgangmoa.big')==='1')d.classList.add('big');d.classList.add('js');window.__consent=g('teukgangmoa_cookie_consent');})();"
ADJS=f"(window.adsbygoogle=window.adsbygoogle||[]).requestNonPersonalizedAds=window.__consent==='accepted'?0:1;"

def page(path,title,desc,body,ads=False,ld=(),og=None,index=True,kind='website',main=''):
    """path는 /로 시작. og=(큰 글자, 작은 글자, 색 분야)를 주면 공유 이미지를 따로 만듭니다."""
    url=SITE+('/' if path=='/index.html' else path); f=path[1:]
    if f in OLD: title=OLD[f][0]
    img='/og-image.png'
    if og:
        img='/og/'+(f[:-5].replace('/','-'))+'.jpg'; OG.append(dict(f=img[1:],t=og[0],s=og[1],c=og[2]))
        if os.path.exists(ROOT+img): img+='?v='+ver(img[1:])
    ldj=''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace('</','<\\/')+'</script>\n' for x in ld)
    ad=f'<script>{ADJS}</script>\n<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>\n' if ads else ''
    s=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(html.unescape(title))}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1' if index else 'noindex, follow'}">
<meta name="theme-color" content="#EFEEE6">
<link rel="canonical" href="{url}">
<meta name="naver-site-verification" content="{NAVER}">
<meta property="og:type" content="{kind}">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="특강모아">
<meta property="og:title" content="{e(html.unescape(title))}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>{HEADJS}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=JetBrains+Mono:wght@400;500&family=Noto+Serif+KR:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/css/style.css?v={ver('css/style.css')}">
{ad}{ldj}</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="site-header"><div class="bar wrap">
<a href="/" class="brand">특강모아 <span class="stub">No. 001-{PL[-1]['num']}</span></a>
<nav class="main-nav" aria-label="분야 메뉴"><a class="now" href="/now.html">접수 중</a>{NAV}</nav>
<div class="tools"><button type="button" class="tool" data-search-open aria-label="검색 열기">{ic('search')}</button><button type="button" class="tool txt" data-big aria-pressed="false" aria-label="큰 글씨">가+</button><button type="button" class="tool" data-theme-btn aria-pressed="false" aria-label="어두운 화면">{ic('moon')}</button>
<details class="menu"><summary class="tool" aria-label="전체 메뉴">{ic('menu')}</summary><div class="menu-panel"><div class="only-m"><b>분야</b><a href="/now.html">접수 중인 강연</a>{NAV}</div>{MENU}</div></details></div>
</div></header>
<main id="main"{main}>
{body}
</main>
<footer><div class="wrap"><div class="foot-top"><div><div class="foot-brand">특강모아</div><p>직접 가서 듣는 강연과 강좌의 신청처를 안내합니다. 신청과 결제는 각 기관에서 진행됩니다.</p></div>
<div class="foot-links"><a href="/about.html">사이트 소개</a><a href="/criteria.html">수록 기준</a><a href="/updates.html">바뀐 내용</a><a href="/contact.html">문의</a><a href="/privacy.html">개인정보처리방침</a><a href="/terms.html">이용약관</a><button type="button" class="linkbtn" data-consent-open>쿠키 설정</button></div></div>
<div class="perforation"></div><div class="copyright">&copy; 2026 특강모아</div></div></footer>
<div class="cmp-bar" id="cmp-bar" hidden><span></span><a class="btn primary small" href="/compare.html">비교하기</a><button type="button" class="linkbtn" data-cmp-clear>비우기</button></div>
<dialog id="search" aria-label="사이트 검색"><form method="dialog"><input type="search" id="q" placeholder="이름, 지역, 주제로 찾기" autocomplete="off" aria-label="검색어"><button class="tool txt">닫기</button></form><div id="q-out" aria-live="polite"></div></dialog>
<div class="cookie-banner" id="cookie-banner" role="region" aria-label="쿠키 선택"><div class="row"><p>광고에 쿠키를 씁니다. 동의하면 맞춤 광고를, 거부하면 맞춤이 아닌 광고만 요청합니다. <a href="/privacy.html">자세히 보기</a></p><div class="actions"><button class="decline" id="cookie-decline" type="button">거부</button><button class="accept" id="cookie-accept" type="button">동의</button></div></div></div>
<script defer src="/js/data.js?v={ver('js/data.js')}"></script>
<script defer src="/js/site.js?v={ver('js/site.js')}"></script>
</body>
</html>
'''
    fp=os.path.join(ROOT,f); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(s)
    if index: SITEMAP.append((url,title,desc))

def head(cr,h1,sub,extra=''): return f'<section class="page-head"><div class="wrap">{crumbs(cr)}<h1>{h1}</h1><p class="sub">{sub}</p>{extra}</div></section>'
def simple(path,title,h1,desc,inner,**k):
    """안내·도구 페이지"""
    cr=[('특강모아','/'),(h1,None)]; ld=list(k.pop('ld',[]))+[ldcr(cr,path)]
    page(path,title+' | 특강모아',desc,head(cr,h1,desc)+f'<div class="wrap page-body">{inner}</div>',ld=ld,**k)
def org(): return {"@type":"Organization","name":"특강모아","url":SITE+'/',"logo":SITE+'/apple-touch-icon.png'}

# ── 화면에서 쓰는 자료 ──
os.makedirs(ROOT+'/js',exist_ok=True)
idx=[dict(u=href(p),t=p['name'],k='신청처',s=p['tag'],w=' '.join([p['top'],p['regl'],p['loc'],CATS[p['cat']][0],' '.join(REG.get(r,'') for r in p['reg']),p['feel']])) for p in PL]
idx+=[dict(u=f'/guide/{g["id"]}.html',t=g['title'],k='가이드',s=g['desc'],w=g['kind']) for g in GUIDES]
idx+=[dict(u=f'/region/{r["id"]}.html',t=r['name']+' 강연',k='지역',s=r['name']+'에서 갈 수 있는 신청처',w=re.sub(r'[^가-힣 ]',' ',r['body'])[:500]) for r in RG]
idx+=[dict(u=f'/vs/{v["id"]}.html',t=f'{short(v["a"])} vs {short(v["b"])}',k='비교',s=v['line'],w='') for v in VS]
idx+=[dict(u=u,t=n,k='메뉴',s='',w=w) for u,n,w in [('/now.html','접수 중인 강연','이번 달 신청 마감'),('/calendar.html','접수 달력','캘린더 일정 학기 봄학기'),('/free.html','무료 강연','공짜 무료'),('/calc.html','비용 계산기','환불 재료비 교통비'),('/find.html','5문항 추천 찾기','추천 테스트'),('/notes.html','찜·수강 노트','기록 메모'),('/checklist.html','준비물 체크리스트','준비물'),('/glossary.html','용어 풀이',' '.join(t for t,_ in TERMS)),('/start.html','처음 오셨나요?','초보 시작'),('/situations.html','상황별로 찾기','혼자 아이 퇴근 부모님')]]
places={p['id']:dict(n=p['name'],c=CATS[p['cat']][0],k=p['cat'],f=p['fee'],fl=p['feel'],r=p['reg'],rl=p['regl'],y=p['cyc'],d=p['day'],w=p['who'],e=p['easy'],fit=p['fit'],no=p['not'],p=p['price'],rf=p['ref'],l=p['loc'],u=p['url']) for p in LIVE}
open(ROOT+'/js/data.js','w',encoding='utf-8').write('window.TM='+json.dumps(dict(places=places,index=idx,reg=REG,day=DAYS,who=WHO,fee=FEE),ensure_ascii=False,separators=(',',':'))+';\n')

# ── 달력 파일(.ics) ──
def esc(s): return s.replace('\\','\\\\').replace(',','\\,').replace(';','\\;').replace('\n','\\n')
def fold(l):
    o=[];b=l
    while len(b.encode())>73:
        n=0
        for i,ch in enumerate(b):
            n+=len(ch.encode())
            if n>72: break
        o.append(b[:i]); b=' '+b[i:]
    return '\r\n'.join(o+[b])
def vev(uid,d,title,desc,url):
    x=datetime.date.fromisoformat(d)
    return '\r\n'.join(fold(l) for l in ['BEGIN:VEVENT','UID:'+uid+'@teukang-moa','DTSTAMP:20261225T000000Z','DTSTART;VALUE=DATE:'+x.strftime('%Y%m%d'),'DTEND;VALUE=DATE:'+(x+datetime.timedelta(1)).strftime('%Y%m%d'),'SUMMARY:'+esc(title),'DESCRIPTION:'+esc(desc),'URL:'+url,'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+esc(title),'TRIGGER:-PT15H','END:VALARM','END:VEVENT'])
def ics(name,evs): 
    os.makedirs(ROOT+'/ics',exist_ok=True)
    open(f'{ROOT}/ics/{name}.ics','w',encoding='utf-8',newline='').write('\r\n'.join(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//teukang-moa//KO','CALSCALE:GREGORIAN','X-WR-CALNAME:특강모아 접수 달력']+evs+['END:VCALENDAR',''])) 
allv=[]
for (i,pid,t,rs,re_,s,en,tm,fee,loc,u,memo) in EV:
    v=[]; info=f'{short(P[pid])} / {loc} / {tm or "시간은 공식 페이지 확인"} / {fee}\n{memo}'
    if rs>=UPDATED: v.append(vev(i+'-rs',rs,'[접수 시작] '+t,info,u))
    if re_: v.append(vev(i+'-re',re_,'[접수 마감] '+t,info,u))
    v.append(vev(i+'-ev',s,t,info,u)); ics(i,v); allv+=v
for i,pid,t,d,memo in GUESS: v=[vev(i,d,t,memo+' 올해 날짜는 아직 발표되지 않았으니 공식 사이트에서 확인하세요.',P[pid]['url'])]; ics(i,v); allv+=v
ics('all',allv)
def evcard(E):
    i,pid,t,rs,re_,s,en,tm,fee,loc,u,memo=E; p=P[pid]
    when=dk(s)+('' if s==en else ' ~ '+dk(en))
    reg='신청 없이 참석' if i.startswith('museum') else ' ~ '.join(x for x in [dk(rs) if rs else '', dk(re_) if re_ else ''] if x) or '공식 페이지에서 확인'
    if rs and not re_: reg=dk(rs)+'부터'
    if re_ and not rs: reg=dk(re_)+'까지'
    return f'''<article class="ev c-{p['cat']}" data-rs="{rs}" data-re="{re_}" data-s="{s}" data-e="{en}" data-walk="{1 if i.startswith('museum') else ''}"><div class="ev-date"><b>{int(s[8:])}</b><span>{int(s[5:7])}월</span></div><div><span class="state">확인 중</span><h3>{e(t)}</h3><p class="ev-org"><a href="{href(p)}">{e(p['name'])}</a></p><dl><dt>접수</dt><dd>{reg}</dd><dt>일정</dt><dd>{when}{' '+e(tm) if tm else ''}</dd><dt>비용</dt><dd>{e(fee)}</dd><dt>장소</dt><dd>{e(loc)}</dd></dl><p class="memo">{e(memo)}</p><div class="tk-act"><a class="btn primary small" href="{e(u)}" target="_blank" rel="noopener nofollow">일정 출처 보기</a><a class="btn ghost small" href="/ics/{i}.ics">달력에 넣기</a></div></div></article>'''
def guesscard(g):
    i,pid,t,d,memo=g
    return f'<article class="ev guess" data-s="{d}" data-e="{d}"><div class="ev-date"><b>{int(d[8:])}</b><span>{int(d[5:7])}월</span></div><div><span class="state plain">지난번 날짜 기준</span><h3>{e(t)}</h3><p class="memo">{e(memo)}</p><div class="tk-act"><a class="btn ghost small" href="{href(P[pid])}">신청 방법</a><a class="btn ghost small" href="/ics/{i}.ics">달력에 넣기</a></div></div></article>'

# ── 홈 ──
FILT='''<form class="filters" id="filters" aria-label="조건으로 고르기" onsubmit="return false">'''+''.join(f'<label>{n}<select data-f="{k}"><option value="">전체</option>'+''.join(f'<option value="{a}">{b}</option>' for a,b in o.items())+'</select></label>' for k,n,o in [('fee','비용',FEE),('reg','지역',REG),('day','시간',DAYS),('who','누가',WHO)])+'<button type="reset" class="btn ghost small">초기화</button><p id="f-count" aria-live="polite"></p></form>'
HF=[('오프라인 강연·강좌는 어디서 신청하나요?',f'각 기관의 공식 사이트에서 신청합니다. 특강모아에는 지금 신청할 수 있는 {len(LIVE)}곳의 신청 방법과 공식 링크가 있습니다.'),('돈을 내지 않고 들을 수 있는 강연은 어디에 있나요?','서울도서관, 국립중앙박물관, 부산도서관, 울산도서관, 대전시민대학처럼 공공 기관에 많습니다. [무료 강연 모음](/free.html)에서 조건과 함께 보세요.'),('특강모아에서 바로 신청할 수 있나요?','아니요. 강좌를 팔거나 예약을 대신하지 않습니다. 상세 페이지의 공식 사이트 버튼으로 이동해 신청하세요.'),('온라인 강의도 있나요?','온라인 강의가 중심인 곳은 싣지 않습니다. 현장 수업과 화상 수업을 함께 여는 곳은 상세 페이지에 표시했습니다.'),('정보는 언제 확인했나요?',f'{UPD}에 확인했습니다. 상세 페이지마다 공식 페이지로 확인한 것과 확인하지 못한 것을 나눠 적었습니다.')]
secs=''
for c,(n,sh,code) in CATS.items():
    ps=[p for p in LIVE if p['cat']==c]; ex=len(ps)-3
    secs+=f'''<section class="cat-sec" data-cat="{c}"><div class="section-head"><div><h2>{ic(c)} {n}</h2><p class="section-desc">{T.CAT[c]['desc']}</p></div><a class="code" href="/category/{c}.html">고르는 법 보기</a></div><div class="card-grid fold">{''.join(card(p) for p in ps)}</div>{f'<button type="button" class="btn ghost small expand" data-expand>나머지 {ex}곳 펼치기</button>' if ex>0 else ''}</section>'''
nfree=sum(p['fee']=='free' for p in LIVE)
home=f'''<section class="hero"><div class="wrap hero-in"><div><div class="eyebrow">On-site Lecture Directory</div>
<h1>내가 직접 가서<br>듣는 오프라인 강연</h1>
<p class="lede">문화센터, 도서관 강연, 직무 특강, 북토크, 원데이클래스를 어디서 어떻게 신청하는지 알려 드립니다.</p>
<button type="button" class="searchbox" data-search-open>{ic('search')}<span>이름, 지역, 주제로 찾기</span></button>
<div class="quick"><span>많이 찾는 말</span>{''.join(f'<button type="button" data-q="{q}">{q}</button>' for q in ['무료','부산','요리','재테크','아이','북토크'])}</div></div>
<aside class="hero-ticket"><div class="ht-top"><span>처음 오셨나요?</span><b>3단계</b></div><ol><li>갈 수 있는 요일 하나 정하기</li><li>무료나 하루짜리 고르기</li><li>공식 사이트에서 신청하기</li></ol><a href="/start.html">차근차근 보기</a></aside></div></section>
<section class="section first"><div class="wrap">
<h2 class="sr">한눈에 요약</h2><div class="stats"><a href="#places"><b>{len(LIVE)}</b><span>신청할 수 있는 곳</span></a><a href="/free.html"><b>{nfree}</b><span>대부분 무료인 곳</span></a><a href="/regions.html"><b>{len(RG)+1}</b><span>지역별 안내</span></a><a href="/guides.html"><b>{len(GUIDES)}</b><span>가이드 글</span></a></div>
<div class="sit"><h2>어떤 상황인가요?</h2><div>{''.join(f'<a href="/situations.html#{s[0]}">{s[1]}</a>' for s in SIT)}<a class="hl" href="/find.html">잘 모르겠어요, 추천받기</a></div></div>
<div class="section-head"><div><h2>곧 열리는 강연</h2><p class="section-desc">날짜를 확인한 일정입니다. 지난 일정은 자동으로 빠집니다.</p></div><a class="code" href="/now.html">모두 보기</a></div>
<div class="ev-list" data-ev-limit="3">{''.join(evcard(x) for x in EV)}</div></div></section>
<section class="section" id="places"><div class="wrap"><div class="section-head"><div><h2>신청처 모두 보기</h2><p class="section-desc">조건을 고르면 맞는 곳만 남습니다.</p></div></div>{FILT}{secs}<p class="empty" id="f-empty" hidden>조건에 맞는 곳이 없습니다. 조건을 하나 줄여 보세요.</p></div></section>
<section class="section"><div class="wrap"><div class="section-head"><div><h2>신청하기 전에 읽어 두면 좋은 글</h2></div><a class="code" href="/guides.html">{len(GUIDES)}편 모두 보기</a></div><div class="g-grid">{''.join(f'<a href="/guide/{g["id"]}.html"><span>{g["kind"]}</span><b>{e(g["title"])}</b><p>{e(g["desc"])}</p></a>' for g in GUIDES[:6])}</div>{faq(HF)}</div></section>'''
page('/index.html','',OLD['index.html'][1],home,ads=True,ld=[{"@context":"https://schema.org","@type":"WebSite","name":"특강모아","url":SITE+'/',"inLanguage":"ko-KR","description":OLD['index.html'][1]},dict({"@context":"https://schema.org","email":MAIL},**org()),{"@context":"https://schema.org","@type":"ItemList","name":"직접 가서 듣는 오프라인 강연·강좌 신청처","numberOfItems":len(LIVE),"itemListElement":[{"@type":"ListItem","position":i+1,"name":p['name'],"url":SITE+href(p)} for i,p in enumerate(LIVE)]},ldfaq(HF)],og=('내가 직접 가서\n듣는 오프라인 강연','특강모아','culture'))

# ── 분야 ──
for c,(n,sh,code) in CATS.items():
    path=f'/category/{c}.html'; X=T.CAT[c]; ps=[p for p in PL if p['cat']==c]
    base=[p for p in ps if int(p['num'])<=19 and not p['end']]; new=[p for p in ps if int(p['num'])>19]; dead=[p for p in ps if p['end']]
    if c=='culture': base,new=base+new,[]
    lst=f'<div id="places">{cards(base)}'+(f'<h2 class="block-title">함께 볼 만한 {len(new)}곳</h2>{cards(new)}' if new else '')+(f'<h2 class="block-title">운영이 끝난 곳</h2>{cards(dead)}' if dead else '')+'<p class="empty" id="f-empty" hidden>조건에 맞는 곳이 없습니다. 조건을 하나 줄여 보세요.</p></div>'
    al=base+new; cr=[('특강모아','/'),(n,None)]
    tb=table(['신청처','비용','지역','접수'],[[f'<a href="{href(p)}">{e(p["name"])}</a>',e(p['feel']),e(p['regl']),e(p['cyc'])] for p in al])
    vs=[v for v in VS if v['a']['cat']==c]
    body=head(cr,html.unescape(OLD[path[1:]][2]),X['desc'])+f'''<div class="wrap page-body"><div class="easy"><b>쉽게 말하면</b><p>{X['easy']}</p></div>{FILT}{lst}
<h2 class="block-title">한눈에 비교</h2>{tb}
<div class="prose">{md(X['body'])}</div>{'<h2 class="block-title">둘 중에 고민된다면</h2><div class="linkrow">'+''.join(f'<a href="/vs/{v["id"]}.html">{short(v["a"])} vs {short(v["b"])}</a>' for v in vs)+'</div>' if vs else ''}{faq(X['faq'])}<p class="updated">확인일 {UPD}</p></div>'''
    page(path,'',f'{n}에서 고를 만한 {len(al)}곳의 비용, 지역, 접수 시기를 비교하고 고르는 기준을 정리했습니다. {", ".join(short(p) for p in al[:4])} 등.',body,ads=True,ld=[ldcr(cr,path),{"@context":"https://schema.org","@type":"ItemList","name":n,"numberOfItems":len(al),"itemListElement":[{"@type":"ListItem","position":i+1,"name":p['name'],"url":SITE+href(p)} for i,p in enumerate(al)]},ldfaq(X['faq'])],og=(n,'고르는 법과 신청처 비교',c))

# ── 상세 ──
def link(u,t='출처'): return f' <a class="srcl" href="{e(u)}" target="_blank" rel="noopener nofollow">{t}</a>' if u else ''
def similar(p):
    def sc(q): return (q['cat']==p['cat'])*2+len(set(q['reg'])&set(p['reg']))*.3+(q['fee']==p['fee'])*.6+len(set(q['who'])&set(p['who']))*.4+(int(p['num'])*7+int(q['num'])*13)%10/20
    return sorted([q for q in LIVE if q is not p],key=lambda q:-sc(q))[:3]
for p in PL:
    path=href(p); n=p['name']; c=p['cat']; cr=[('특강모아','/'),(CATS[c][0],f'/category/{c}.html'),(n,None)]
    evs=[x for x in EV if x[1]==p['id']]; gs=[g for g in GUESS if g[1]==p['id']]
    gd=[g for g in GUIDES if p['id'] in g['rel']]; vs=[v for v in VS if p in (v['a'],v['b'])]; rg=[r for r in RG if p['id'] in r['rel']]
    day=', '.join(DAYS[d] for d in p['day'])
    cta='' if p['end'] else f'<a class="btn primary" href="{e(p["url"])}" target="_blank" rel="noopener nofollow">공식 사이트 열기</a><button type="button" class="btn ghost" data-save="{p["id"]}" aria-pressed="false">{ic("heart")}<span>찜</span></button><button type="button" class="btn ghost" data-cmp="{p["id"]}" aria-pressed="false"><span>비교 담기</span></button>'
    hd=f'''<section class="platform-head c-{c}"><div class="wrap">{crumbs(cr)}<div class="ph"><div class="ph-ic">{ic(c)}</div><div><div class="badge-row"><span class="chip">No. {p['num']}</span><span class="chip">{LV[p['lv']]}</span>{'<span class="chip warn">운영 종료</span>' if p['end'] else ''}</div><h1>{e(n)}</h1><p class="sub">{e(p['tag'])}</p><div class="cta-row">{cta}</div></div></div></div></section>'''
    if p['end']:
        alt=[P[x] for x in 'emart-culture lottemart-culture hyundai-culture lotte-culture'.split()]
        top=f'<div class="notice"><b>홈플러스 문화센터는 운영이 끝났습니다.</b><p>2026년 9월 사업 종료가 보도됐고, 10월 27일 종료 공지가 나왔습니다. 11월 27일부터는 여러 마트 매장도 임시 휴업에 들어갔습니다. 새로 배울 곳을 찾는다면 아래 네 곳부터 보세요.</p></div>{cards(alt)}'
        info=''
    else:
        top=''; info='<div class="info-grid">'+''.join(f'<div class="cell"><div class="k">{k}</div><div class="v">{e(v)}</div></div>' for k,v in [('비용',p['feel']),('지역',p['regl']),('접수',p['cyc']),('시간',day or '행사마다')])+'</div>'
    evh=f'<h2 class="block-title" id="ev">확인한 일정</h2><div class="ev-list">{"".join(evcard(x) for x in evs)}{"".join(guesscard(g) for g in gs)}</div>' if evs or gs else ''
    body=hd+f'''<div class="wrap page-body detail"><div class="d-main">{top}<div class="easy"><b>쉽게 말하면</b><p>{e(p['easy'])}</p></div>{info}
<div class="fitrow"><div class="fit"><b>잘 맞는 사람</b><p>{e(p['fit'])}</p></div><div class="nofit"><b>이런 사람에겐 안 맞아요</b><p>{e(p['not'])}</p></div></div>
<h2 class="block-title" id="steps">{'환불과 정리 순서' if p['end'] else '신청하는 순서'}</h2><ol class="steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ol>
<h2 class="block-title" id="cost">비용과 환불</h2><div class="prose"><p><strong>비용</strong> {e(p['price'])}{link(p.get('psrc',''))}</p><p><strong>환불</strong> {e(p['ref'])}{link(p.get('rsrc',''))}</p></div>
{evh}<div class="prose">{md(p['body'])}</div>
<h2 class="block-title" id="place">가는 길과 문의</h2><dl class="where"><dt>위치</dt><dd>{e(p['loc'])}</dd><dt>주차</dt><dd>{e(p['park'])}</dd><dt>문의</dt><dd>{e(p['tel'])}</dd></dl>
{faq(p['faq'])}
<div class="unk"><b>확인하지 못한 것</b><p>{e(p['unk'])}</p></div>
<p class="updated">확인일 <time datetime="{UPDATED}">{UPD}</time>. 본 자료: {', '.join(f'<a href="{e(u)}" target="_blank" rel="noopener nofollow">{e(t)}</a>' for u,t in p['src'])}</p></div>
<aside class="d-side">{'<div><b>비교해 보기</b>'+''.join(f'<a href="/vs/{v["id"]}.html">{short(v["a"])} vs {short(v["b"])}</a>' for v in vs)+'</div>' if vs else ''}{'<div><b>함께 읽을 글</b>'+''.join(f'<a href="/guide/{g["id"]}.html">{e(g["title"])}</a>' for g in gd[:3])+'</div>' if gd else ''}{'<div><b>지역 안내</b>'+''.join(f'<a href="/region/{r["id"]}.html">{r["name"]}</a>' for r in rg)+'</div>' if rg else ''}<div><b>계산해 보기</b><a href="/calc.html">재료비와 교통비까지 더하기</a></div></aside>
{'' if p['end'] else '<section class="related"><h2>비슷한 신청처</h2>'+cards(similar(p))+'</section>'}</div>
{'' if p['end'] else f'<div class="sticky-cta"><a class="btn primary" href="{e(p["url"])}" target="_blank" rel="noopener nofollow">공식 사이트 열기</a></div>'}'''
    if p['end']: desc='홈플러스 문화센터는 2026년에 운영이 끝났습니다. 남은 수강료 환불 순서, 고객센터 연락처, 옮길 만한 다른 문화센터를 정리했습니다.'
    else: desc=f'{n} 신청 순서와 비용({p["feel"]}), 환불 기준, 위치를 정리했습니다. {p["fit"]}에게 맞습니다.'
    page(path,f'{n} 신청 방법·비용 | 특강모아',desc,body,ads=True,ld=[{"@context":"https://schema.org","@type":"WebPage","name":n,"url":SITE+path,"description":desc,"inLanguage":"ko-KR","dateModified":UPDATED,"isPartOf":{"@type":"WebSite","name":"특강모아","url":SITE+'/'}},ldcr(cr,path),ldfaq(p['faq'])],og=(short(p),'운영 종료 안내와 대체할 곳' if p['end'] else '신청 방법·비용·환불',c),main=' class="has-cta"')

# ── 가이드 ──
for i,g in enumerate(GUIDES):
    path=f'/guide/{g["id"]}.html'; cr=[('특강모아','/'),('가이드','/guides.html'),(g['title'],None)]; b=md(g['body'])
    toc=''.join(f'<a href="#s{k+1}">{e(t)}</a>' for k,t in enumerate(re.findall(r'^## (.+)$',g['body'],re.M)))
    nx=[GUIDES[(i+k)%len(GUIDES)] for k in (1,2)]
    body=head(cr,e(g['title']),e(g['desc']),f'<p class="by">{g["kind"]} · {UPD} · 읽는 데 {max(2,round(len(g["body"])/500))}분</p>')+f'<div class="wrap page-body detail"><article class="prose d-main">{b}</article><aside class="d-side"><div><b>이 글의 순서</b>{toc}</div></aside><section class="related"><h2>글에 나온 신청처</h2>{cards([P[r] for r in g["rel"]])}<h2>이어서 읽기</h2><div class="linkrow">{"".join(f"""<a href="/guide/{x["id"]}.html">{e(x["title"])}</a>""" for x in nx)}</div></section></div>'
    page(path,g['title']+' | 특강모아',g['desc']+'. '+plain(b)[:90].rsplit(' ',1)[0]+'…',body,ads=True,kind='article',ld=[{"@context":"https://schema.org","@type":"Article","headline":g['title'],"description":g['desc'],"datePublished":UPDATED,"dateModified":UPDATED,"inLanguage":"ko-KR","mainEntityOfPage":SITE+path,"author":org(),"publisher":org()},ldcr(cr,path)],og=(g['title'],'가이드 · '+g['kind'],['culture','public','business','salon','oneday'][i%5]))
kinds=list(dict.fromkeys(g['kind'] for g in GUIDES))
simple('/guides.html','강연 고르기와 듣기 가이드','가이드 글',f'고르기, 비용, 환불, 준비까지 신청 전에 알아 두면 좋은 글 {len(GUIDES)}편입니다.',''.join(f'<h2 class="block-title">{k}</h2><div class="g-grid">'+''.join(f'<a href="/guide/{g["id"]}.html"><b>{e(g["title"])}</b><p>{e(g["desc"])}</p></a>' for g in GUIDES if g['kind']==k)+'</div>' for k in kinds),og=('강연을 고르고\n잘 듣는 법',f'가이드 {len(GUIDES)}편','salon'))

# ── 1:1 비교 ──
for v in VS:
    a,b=v['a'],v['b']; t=f'{short(a)} vs {short(b)}'; path=f'/vs/{v["id"]}.html'; cr=[('특강모아','/'),('1:1 비교','/vs.html'),(t,None)]
    rows=[[k,e(f(a)),e(f(b))] for k,f in [('비용',lambda p:p['feel']),('지역',lambda p:p['regl']),('접수',lambda p:p['cyc']),('시간',lambda p:', '.join(DAYS[d] for d in p['day'])),('맞는 사람',lambda p:p['fit']),('안 맞는 사람',lambda p:p['not']),('금액 예시',lambda p:p['price']),('환불',lambda p:p['ref'])]]
    body=head(cr,e(t),e(v['line']))+f'<div class="wrap page-body"><div class="prose">{md(v["body"])}</div><h2 class="block-title">나란히 보기</h2>{table(["항목",e(short(a)),e(short(b))],rows,"vs")}<h2 class="block-title">신청 방법 보기</h2>{cards([a,b])}<p class="updated">확인일 {UPD}</p></div>'
    page(path,t+' 비교 | 특강모아',f'{t}, {v["line"]}. 비용, 접수, 환불, 맞는 사람을 나란히 비교했습니다.',body,ads=True,ld=[ldcr(cr,path)],og=(f'{short(a)}\nvs {short(b)}',v['line'],a['cat']))
simple('/vs.html','강연·강좌 신청처 1:1 비교','1:1 비교','비슷해 보이는 두 곳이 어떻게 다른지 짧게 정리했습니다.','<div class="g-grid">'+''.join(f'<a href="/vs/{v["id"]}.html"><b>{short(v["a"])} vs {short(v["b"])}</b><p>{e(v["line"])}</p></a>' for v in VS)+'</div><p>다른 두 곳을 비교하려면 <a class="u" href="/compare.html">비교함</a>에 직접 담아 보세요.</p>',og=('둘 중에\n어디로 갈까','신청처 1:1 비교','business'))

# ── 지역 ──
for r in RG:
    path=f'/region/{r["id"]}.html'; cr=[('특강모아','/'),('지역별 안내','/regions.html'),(r['name'],None)]; evs=[x for x in EV if x[1] in r['rel'] and r['id'] in P[x[1]]['reg'] and P[x[1]]['reg']==[r['id']]]
    body=head(cr,f'{r["name"]}에서 듣는 강연·강좌',f'{r["name"]}에서 갈 수 있는 신청처와 접수 시기입니다.')+f'<div class="wrap page-body"><div class="prose">{md(r["body"])}</div>{"<h2 class=block-title>확인한 일정</h2><div class=ev-list>"+"".join(evcard(x) for x in evs)+"</div>" if evs else ""}<h2 class="block-title">신청처</h2>{cards([P[i] for i in r["rel"]])}<p class="updated">확인일 {UPD}</p></div>'
    page(path,f'{r["name"]} 강연·강좌 신청처 | 특강모아',f'{r["name"]}에서 갈 수 있는 {", ".join(short(P[i]) for i in r["rel"][:3])} 등의 강연과 강좌, 접수 시기, 고르는 법을 정리했습니다.',body,ads=True,ld=[ldcr(cr,path)],og=(f'{r["name"]}에서\n듣는 강연','지역별 안내','public'))
seoul=[p for p in LIVE if p['reg']==['seoul']]
simple('/regions.html','지역별 강연·강좌 안내','지역별 안내','가까운 곳부터 찾아보세요. 전국에 지점이 있는 곳은 여러 지역에 함께 실었습니다.','<div class="g-grid">'+''.join(f'<a href="/region/{r["id"]}.html"><b>{r["name"]}</b><p>{", ".join(short(P[i]) for i in r["rel"][:3])} 등</p></a>' for r in RG)+f'''</div><div class="prose"><h2>강원에 산다면</h2><p>강원 지역은 직접 확인한 신청처가 아직 적습니다. 백화점 문화센터를 찾는다면 AK플라자 원주점의 <a href="/platform/akplaza-academy.html">문화아카데미</a>가 있습니다. 시·군 도서관과 평생학습관은 지역 이름에 '평생학습'을 붙여 검색해 보세요.</p><h2>제주에 산다면</h2><p>제주에서 확인을 마친 신청처는 아직 없습니다. 전국 행사를 모으는 <a href="/platform/eventus.html">이벤터스</a>에서 지역을 제주로 고르고, 사는 곳의 공공도서관 공지를 함께 보세요.</p></div><h2 class="block-title">서울에만 있는 곳</h2>{cards(seoul)}''',ads=True,og=('우리 동네에서\n듣는 강연','지역별 안내','public'))

# ── 무료 ──
fr=[p for p in LIVE if p['fee']=='free']; mx=[p for p in LIVE if p['fee']=='mix']
simple('/free.html','무료 강연 모음','무료 강연 모음',f'대부분 무료로 여는 {len(fr)}곳과, 유료 사이에서 무료 강연을 찾을 수 있는 {len(mx)}곳입니다.',f'''<div class="easy"><b>쉽게 말하면</b><p>도서관, 박물관, 시민대학부터 보세요. 회원가입이 필요한 곳이 많으니 먼저 가입해 두면 좋습니다.</p></div>{FILT}<div id="places"><h2 class="block-title">대부분 무료인 곳</h2>{cards(fr)}<h2 class="block-title">무료와 유료가 섞인 곳</h2>{cards(mx)}<p class="empty" id="f-empty" hidden>조건에 맞는 곳이 없습니다.</p></div>
<h2 class="block-title">무료지만 확인할 조건</h2>{table(['곳','조건'],[[f'<a href="{href(P[i])}">{short(P[i])}</a>',t] for i,t in [('seoul-library','두 번 이상 말없이 빠지면 90일 동안 참여가 제한될 수 있습니다.'),('national-museum','상설전시 해설은 무료, 특별전은 관람권이 필요합니다.'),('seoul-citizen-univ','4주 이하는 무료이고 5주는 1만 원, 10주는 2만 원입니다.'),('ulsan-library','정회원만 신청할 수 있고 일부 강좌는 재료비를 냅니다.'),('daejeon-citizen','화상으로 여는 강좌가 섞여 있습니다.')]])}
<div class="prose"><h2>무료 강연에서 상품을 권한다면</h2><p>공공 기관이 아닌 곳의 무료 세미나는 상품을 알리는 자리일 수 있습니다. 끝난 뒤의 상담은 거절해도 됩니다. 구분하는 방법은 <a href="/guide/free-lectures.html">무료 강연 고르는 법</a>에 적었습니다.</p></div><p class="updated">확인일 {UPD}</p>''',ads=True,og=('돈 내지 않고\n듣는 강연','무료 강연 모음','oneday'))

# ── 접수 중 / 달력 ──
simple('/now.html','이번 달 접수 중인 강연','접수 중인 강연','날짜와 출처를 확인한 일정만 실었습니다. 오늘 날짜에 맞춰 지난 일정은 자동으로 빠집니다.',f'''<p class="updated">{UPD}에 확인했습니다. 남은 자리는 바뀌니 신청 전에 출처를 열어 보세요.</p><div class="ev-list" id="ev-all">{''.join(evcard(x) for x in EV)}</div><p class="empty" id="ev-empty" hidden>확인해 둔 일정이 모두 지났습니다. 아래 공지 확인일이나 각 신청처의 공식 사이트를 보세요.</p>
<h2 class="block-title">곧 공지가 나올 접수</h2><p class="section-desc">2027년 날짜가 아직 발표되지 않은 곳입니다. 2026년 날짜를 보고 공지를 확인할 날을 잡았습니다.</p><div class="ev-list">{''.join(guesscard(g) for g in GUESS)}</div>''',og=('지금 신청할 수\n있는 강연','접수 중·접수 예정','salon'))
TERM=[['롯데백화점','2026 봄 (대구·상인점)','1월 22일 기존, 23일 신규','3월 1일 ~ 5월 31일'],['갤러리아','2026 봄','1월 23일 ~ 2월 28일','3월 3일 ~ 5월 말'],['신세계','2026 봄','2월 3일 기존, 4일 신규','2월 23일 ~ 5월 29일'],['롯데백화점','2026 겨울 (서울)','10월 22일 기존, 23일 신규','12월 1일 ~ 2027년 2월 28일'],['대전시민대학','2026 1학기','1월 13일 ~ 19일','공고 확인'],['대전시민대학','2026 2학기','4월 14일 ~ 20일','공고 확인'],['서울시민대학','2026 계절학기','2월 5일 오전 9시 30분','2월 24일 ~ 3월 20일'],['서울시민대학','2026 다른 학기','8월 11일, 10월 6일','공고 확인']]
CALD=[]
for x in EV:
    if x[3]: CALD.append([x[3],'접수 시작',x[2],'/ics/'+x[0]+'.ics'])
    if x[4]: CALD.append([x[4],'접수 마감',x[2],'/ics/'+x[0]+'.ics'])
    CALD.append([x[5],'행사',x[2],'/ics/'+x[0]+'.ics'])
for g in GUESS: CALD.append([g[3],'공지 확인',g[2],'/ics/'+g[0]+'.ics'])
CALD.sort()
simple('/calendar.html','문화센터·강연 접수 달력','접수 달력','접수 시작일과 마감일을 한 달씩 보고 휴대전화 달력에 넣을 수 있습니다.',f'''<div class="cal" id="cal" data-events="{e(json.dumps(CALD,ensure_ascii=False))}"><div class="cal-head"><button type="button" class="btn ghost small" data-cal="-1">이전 달</button><h2 id="cal-title" aria-live="polite"></h2><button type="button" class="btn ghost small" data-cal="1">다음 달</button></div><div class="cal-grid" id="cal-grid"></div><div id="cal-list" aria-live="polite"></div><noscript><ul>{''.join(f'<li>{dk(d)} {k}: {e(t)}</li>' for d,k,t,_ in CALD)}</ul></noscript></div>
<p><a class="btn primary" href="/ics/all.ics">모든 일정을 내 달력에 넣기</a></p><p class="section-desc">파일을 열면 휴대전화나 컴퓨터의 달력 앱이 뜹니다. 하루 전 오전 9시에 알림이 울리도록 만들었습니다. 알림은 달력 앱의 설정에 따라 다를 수 있습니다.</p>
<h2 class="block-title">학기별 접수일 기록</h2><p class="section-desc">실제로 확인한 지난 날짜입니다. 올해 날짜와 다를 수 있으니 공지를 찾아볼 때를 정하는 데 쓰세요.</p>{table(['곳','학기','접수','수업'],TERM)}<div class="prose"><p>날짜를 읽는 법은 <a href="/guide/term-calendar.html">문화센터 1년 달력</a>에 자세히 적었습니다.</p></div>''',og=('접수일을\n놓치지 않게','문화센터·강연 접수 달력','culture'))

# ── 도구 ──
opt=lambda d:''.join(f'<option value="{k}">{v}</option>' for k,v in d.items())
Q=[('w','누가 들으러 가나요?',WHO),('r','어느 지역이 편한가요?',{k:v for k,v in REG.items() if k!='gangwon'}),('f','비용은 어느 정도가 좋나요?',{'free':'무료면 좋겠어요','low':'5만 원 아래','any':'내용이 좋으면 괜찮아요'}),('d','언제 갈 수 있나요?',DAYS),('k','무엇을 하고 싶나요?',{'culture':'취미나 운동을 꾸준히','public':'교양 강연 듣기','business':'일에 쓸 것 배우기','salon':'책과 사람 만나기','oneday':'하루 만에 만들기·체험'})]
simple('/find.html','나에게 맞는 강연 찾기, 5문항 추천','5문항 추천','다섯 가지를 고르면 맞는 곳 세 군데를 이유와 함께 보여 드립니다.','<form id="quiz">'+''.join(f'<fieldset><legend>{i+1}. {t}</legend><div class="opts">'+''.join(f'<label><input type="radio" name="{k}" value="{a}"><span>{b}</span></label>' for a,b in o.items())+'</div></fieldset>' for i,(k,t,o) in enumerate(Q))+'<button class="btn primary">추천 보기</button><p class="err" id="quiz-err" role="alert"></p></form><div id="quiz-out" aria-live="polite"></div><p class="section-desc">추천은 고른 답과 신청처의 지역, 비용, 시간, 분야가 얼마나 맞는지로만 정합니다. 광고나 제휴는 들어가지 않습니다.</p>',og=('어디로 가면\n좋을까','5문항 추천','oneday'))
plopt=''.join(f'<option value="{p["id"]}">{e(p["name"])}</option>' for p in LIVE)
simple('/compare.html','강연·강좌 신청처 비교함','비교함','두세 곳을 골라 비용, 접수, 환불을 나란히 놓고 보세요.','<div class="picks">'+''.join(f'<label>{i}번째<select data-pick="{i-1}"><option value="">고르기</option>{plopt}</select></label>' for i in (1,2,3))+'</div><div id="cmp-out" aria-live="polite"></div><p class="section-desc">고른 곳은 이 브라우저에만 저장됩니다. 미리 정리해 둔 비교는 <a class="u" href="/vs.html">1:1 비교</a>에서 볼 수 있습니다.</p>',og=('나란히 놓고\n비교하기','신청처 비교함','business'))
num=lambda i,l,v,h='':f'<label>{l}<input type="number" inputmode="numeric" min="0" id="{i}" value="{v}">{f"<small>{h}</small>" if h else ""}</label>'
simple('/calc.html','수강료 총비용·환불 계산기','비용 계산기','재료비와 교통비를 더한 진짜 비용과, 중간에 그만둘 때 돌려받을 금액을 계산합니다.',f'''<section class="calc" id="calc-total"><h2>한 강좌에 드는 돈</h2><div class="form">{num('c-fee','수강료 (원)',90000)}{num('c-n','전체 횟수',12)}{num('c-mat','회당 재료비 (원)',5000)}{num('c-tool','처음에 살 도구 (원)',0)}{num('c-bus','왕복 교통비 (원)',3000)}{num('c-miss','빠질 것 같은 횟수',1)}</div><div class="result" id="c-out" aria-live="polite"></div></section>
<section class="calc" id="calc-ref"><h2>그만두면 돌려받을 돈</h2><p>평생교육법 시행령의 기준으로 계산합니다. 수강료만 계산하며 재료비는 빠집니다.</p><div class="form">{num('r-fee','낸 수강료 (원)',72000)}{num('r-m','전체 개월 수',3)}{num('r-w','한 달 수업 횟수',4)}{num('r-a','지난 수업 횟수',2,'빠진 날도 지난 수업으로 셉니다')}</div><div class="result" id="r-out" aria-live="polite"></div>
<div class="prose"><p>시작 전에는 전액, 그달 수업의 3분의 1이 지나기 전에는 3분의 2, 절반이 지나기 전에는 2분의 1을 돌려받는 기준입니다. 아직 시작하지 않은 달은 전액입니다. <a href="https://www.gangnam.go.kr/office/longlearn/board/longlearn_1/527/view.do?mid=longlearn_notice" target="_blank" rel="noopener">강남구의 계산 예시</a>와 같은 방식입니다. 책방 행사나 원데이클래스에는 맞지 않으며, 기관의 규정이 더 유리할 수도 있습니다.</p></div></section>''',og=('재료비까지\n더하면 얼마','총비용·환불 계산기','culture'))
simple('/notes.html','찜한 곳과 수강 노트','찜·수강 노트','찜한 곳을 모아 보고, 들은 강연을 세 줄로 남기세요. 모두 이 브라우저에만 저장됩니다.','''<h2 class="block-title">찜한 곳</h2><div id="saved" aria-live="polite"></div><h2 class="block-title">수강 노트</h2><form id="note" class="form note"><label>강연 이름<input id="n-t" required maxlength="80"></label><label>들은 날<input type="date" id="n-d"></label><label class="full">기억나는 것<textarea id="n-a" rows="3"></textarea></label><label class="full">내 생각이나 궁금한 것<textarea id="n-b" rows="2"></textarea></label><label class="full">일주일 안에 해 볼 일<input id="n-c" maxlength="120"></label><div class="full"><button class="btn primary">저장</button> <span id="n-msg" role="status"></span></div></form><div id="notes" aria-live="polite"></div><div class="cta-row"><button type="button" class="btn ghost small" id="n-export">글 파일로 내려받기</button><button type="button" class="btn ghost small" id="n-clear">모두 지우기</button></div><p class="section-desc">브라우저의 사이트 데이터를 지우면 노트도 사라집니다. 중요한 내용은 파일로 내려받으세요.</p>''',og=('들은 강연을\n세 줄로 남기기','찜·수강 노트','salon'))
simple('/checklist.html','첫 수업 준비물과 당일 체크리스트','준비물 체크리스트','수업 종류를 고르면 챙길 것이 나옵니다. 표시한 내용은 이 브라우저에 저장됩니다.','<div class="chk-tabs" role="group" aria-label="수업 종류">'+''.join(f'<button type="button" data-tab="{i}" aria-pressed="false">{k}</button>' for i,k in enumerate(T.CHECK) if 0<i<len(T.CHECK)-1)+'</div>'+''.join(f'<section class="chk" data-group="{i}"><h2>{k}</h2>'+''.join(f'<label><input type="checkbox" data-chk="{i}-{j}"><span>{t}</span></label>' for j,t in enumerate(l))+'</section>' for i,(k,l) in enumerate(T.CHECK.items()))+'<div class="cta-row"><button type="button" class="btn ghost small" id="chk-clear">표시 지우기</button><button type="button" class="btn ghost small" onclick="print()">인쇄하기</button></div>',og=('첫 수업 날\n챙길 것','준비물 체크리스트','oneday'))

# ── 초보자 안내 ──
simple('/start.html','처음 오셨나요? 강연 신청 3단계','처음 오셨나요?','강연을 한 번도 신청해 본 적이 없어도 괜찮습니다. 세 단계면 됩니다.','<ol class="start">'+''.join(f'<li><h2>{t}</h2><p>{d}</p><a class="btn ghost small" href="{u}">{b}</a></li>' for t,d,u,b in T.START)+f'''</ol><div class="prose"><h2>첫 강연으로 권하는 곳</h2><p>아무 준비 없이 가려면 수요일 저녁의 국립중앙박물관 해설이 좋습니다. 앉아서 듣고 싶다면 서울도서관, 무언가 만들고 싶다면 솜씨당을 보세요.</p></div>{cards([P['national-museum'],P['seoul-library'],P['somssidang']])}
<h2 class="block-title">취소하면 돈을 돌려받나요?</h2><p class="section-desc">곳마다 다르지만 대체로 이렇습니다. 결제하기 전에 그곳의 규정을 다시 보세요.</p>{table(['어디서 신청했나','시작하기 전','시작한 뒤','조심할 점'],T.REFUND)}
<div class="prose"><h2>글씨가 작다면</h2><p>화면 위의 '가+' 버튼을 누르면 모든 글씨가 커집니다. 한 번 더 누르면 돌아갑니다. 모르는 말이 나오면 <a href="/glossary.html">용어 풀이</a>를 보세요.</p><h2>부모님이나 친구 대신 신청한다면</h2><p>누구의 이름과 아이디로 신청했는지 적어 두세요. 취소 문자가 신청한 사람에게 갈 수 있습니다. 준비할 것은 <a href="/checklist.html">준비물 체크리스트</a>에서 인쇄할 수 있습니다.</p></div>''',og=('처음이어도\n세 단계면 됩니다','처음 오셨나요?','public'))
simple('/situations.html','상황별 강연 찾기','상황별로 찾기','혼자, 아이와, 퇴근 후, 부모님께, 무료만. 상황에 맞는 세 곳씩 골랐습니다.','<div class="linkrow">'+''.join(f'<a href="#{s[0]}">{s[1]}</a>' for s in SIT)+'</div>'+''.join(f'<section class="sitsec" id="{k}"><h2>{n}</h2><p>{d}</p><div class="g-grid">'+''.join(f'<a href="{href(P[i])}"><b>{e(short(P[i]))}</b><p>{t}</p></a>' for i,t in l)+f'</div><a class="u" href="/guide/{g}.html">{next(x["title"] for x in GUIDES if x["id"]==g)}</a></section>' for k,n,d,l,g in SIT),og=('혼자, 아이와,\n퇴근 후','상황별로 찾기','salon'))
simple('/glossary.html','강연·강좌 신청 용어 풀이','용어 풀이',f'신청 화면에 자주 나오는 말 {len(TERMS)}개를 쉬운 말로 풀었습니다.','<label class="gsearch">찾을 말<input type="search" id="g-q" placeholder="예: 대기"></label><dl class="gloss" id="gloss">'+''.join(f'<div><dt>{t}</dt><dd>{d}</dd></div>' for t,d in TERMS)+'</dl><p class="empty" id="g-empty" hidden>그 말은 아직 없습니다.</p>',ld=[{"@context":"https://schema.org","@type":"DefinedTermSet","name":"강연·강좌 신청 용어","hasDefinedTerm":[{"@type":"DefinedTerm","name":t,"description":d} for t,d in TERMS]}],og=('정원, 대기,\n조찬이 무슨 말?','용어 풀이','public'))
prose=lambda t:f'<div class="prose">{md(t)}</div>'
simple('/criteria.html','수록 기준','수록 기준','어떤 곳을 싣고 어떤 곳을 싣지 않는지 공개합니다.',prose(T.CRITERIA))
simple('/updates.html','바뀐 내용 기록','바뀐 내용 기록','언제 무엇을 고쳤는지 남깁니다.',''.join(f'<section class="prose"><h2>{d[:4]}년 {int(d[5:7])}월 {int(d[8:])}일</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in l)}</ul></section>' for d,l in T.UPDATES))
simple('/about.html','','사이트 소개',OLD['about.html'][1],prose(T.ABOUT)); simple('/contact.html','','문의',OLD['contact.html'][1],prose(T.CONTACT))
simple('/privacy.html','','개인정보처리방침',OLD['privacy.html'][1],prose(T.PRIVACY)+'<p><button type="button" class="btn ghost" data-consent-open>쿠키 설정 바꾸기</button></p>'); simple('/terms.html','','이용약관',OLD['terms.html'][1],prose(T.TERMS))
page('/404.html','',OLD['404.html'][1],f'''<section class="page-head"><div class="wrap"><h1>{OLD['404.html'][2]}</h1><p class="sub">주소가 바뀌었거나 없어진 페이지예요. 찾는 곳의 이름이나 지역으로 검색해 보세요.</p><button type="button" class="searchbox" data-search-open>{ic('search')}<span>이름, 지역, 주제로 찾기</span></button></div></section><div class="wrap page-body"><h2 class="block-title">먼저 볼 만한 곳</h2>{cards([P[i] for i in ['seoul-library','hyundai-culture','national-museum','kyobo-vora','busan-library','somssidang']])}<p><a class="btn primary" href="/">특강모아 홈으로</a></p></div>''',index=False)

# ── sitemap, llms ──
open(ROOT+'/sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc><lastmod>{UPDATED}</lastmod></url>\n' for u,_,_ in SITEMAP)+'</urlset>\n')
L=f'# 특강모아\n\n> 직접 현장에 참석해서 듣는 오프라인 강연·강좌 신청처 {len(LIVE)}곳을 5개 분야로 정리한 한국어 안내 사이트. 온라인 강의 중심 플랫폼은 제외. 신청과 결제는 각 공식 사이트에서 진행함.\n\n정보 확인일: {UPDATED} / 문의: {MAIL}\n'
def sec(pre): return ''.join(f'- [{t.split(" | ")[0]}]({u}): {d}\n' for u,t,d in SITEMAP if u.startswith(SITE+pre))
S=L+'\n## 분야\n'+sec('/category/')+'\n## 신청처\n'+sec('/platform/')+'\n## 지역\n'+sec('/region/')+'\n## 비교\n'+sec('/vs/')+'\n## 가이드\n'+sec('/guide/')+f'\n## 일정과 도구\n- [접수 중인 강연]({SITE}/now.html)\n- [접수 달력]({SITE}/calendar.html)\n- [무료 강연 모음]({SITE}/free.html)\n- [수록 기준]({SITE}/criteria.html)\n'
open(ROOT+'/llms.txt','w',encoding='utf-8').write(S)
F=L+''.join(f'\n## {p["name"]}\n- 공식: {p["url"]}\n- 상태: {"운영 종료" if p["end"] else "운영 중"}\n- 지역: {p["regl"]} / 접수: {p["cyc"]}\n- 비용: {p["price"]}\n- 환불: {p["ref"]}\n- 위치: {p["loc"]}\n- 맞는 사람: {p["fit"]}\n- 안 맞는 사람: {p["not"]}\n- 확인하지 못한 것: {p["unk"]}\n' for p in PL)+''.join(f'\n## {g["title"]}\n{g["body"].replace("## ","### ").replace("](/","]("+SITE+"/")}\n' for g in GUIDES)
open(ROOT+'/llms-full.txt','w',encoding='utf-8').write(F)
json.dump(OG,open(ROOT+'/content/og.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(SITEMAP),'쪽 생성, 공유 이미지',len(OG),'장')
