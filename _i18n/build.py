#!/usr/bin/env python3
"""한국어 페이지 14개 → en/ · zh/ 페이지를 만든다.
사용: python3 _i18n/build.py   (저장소 맨 위에서)
한국어 글을 고치거나 더하면 번역이 없는 문장을 알려 준다 → translations.json 에 채우고 다시 실행.
en/ · zh/ 의 html 은 직접 고치지 않는다(다음 실행 때 덮어씀)."""
import re,json,os,sys,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
P='index introduce studio-board studio-chromakey studio-horizon interview studio-live livestream ai-lecture portfolio reviews website pricing contact'.split()
T=json.load(open(R+'_i18n/translations.json',encoding='utf-8'))
K=re.compile('[가-힣]')
TOK=re.compile(r'(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)',re.S)
AT=re.compile(r'\b(alt|aria-label|title|content|placeholder|data-[a-z-]+)="([^"]*[가-힣][^"]*)"')
SITE='https://topflexstudio.com/'
LANG={'ko':('ko','ko_KR',''),'en':('en','en_US','en/'),'zh':('zh-Hans','zh_CN','zh/')}
FLAG=[('ko','kr','한국어'),('en','us','English'),('zh','cn','中文')]
miss=set()
def tr(s,l):
    k=' '.join(s.split())
    if k not in T: miss.add(k); return s
    return T[k][l]
esc=lambda s:s.replace('&','&amp;').replace('<','&lt;')
# 금액처럼 조각난 표기 — 번역표가 아니라 모양째 바꾼다
def money(s,l):
    won=lambda m:'₩{:,}'.format(round(float(m)*10000))
    s=re.sub(r'(\d+\.\d)<small>만</small>',lambda m:won(m[1]),s)
    s=re.sub(r'(\d+\.\d) ~ (\d+\.\d)만',lambda m:won(m[1])+' ~ '+'{:,}'.format(round(float(m[2])*10000)),s)
    s=re.sub(r'<div class="ap">(\d+)~</div><div class="au">만원~</div>',lambda m:f'<div class="ap">{won(m[1])}</div><div class="au">'+{'en':'and up','zh':'起'}[l]+'</div>',s)
    s=re.sub(r'<div class="ap">(\d+\.\d)</div><div class="au">만원</div>',lambda m:f'<div class="ap">{won(m[1])}</div>',s)
    return s
def url(p,l): return SITE+LANG[l][2]+('' if p=='index' else p+'.html')
def alts(p): return ''.join(f'<link rel="alternate" hreflang="{LANG[l][0]}" href="{url(p,l)}">' for l in LANG)+f'<link rel="alternate" hreflang="x-default" href="{url(p,"ko")}">'
LBL={'ko':'언어 선택','en':'Language','zh':'语言'}
def switch(p,l,cta):
    """문의 버튼 + 언어 버튼(지금 언어 국기 하나 — 누르면 세 언어가 펼쳐진다)"""
    up='' if l=='ko' else '../'
    im=lambda f:f'<img src="{up}assets/img/flags/{f}.svg" alt="" width="24" height="24">'
    a=''
    for k,f,n in FLAG:
        h=p+'.html' if k==l else up+LANG[k][2]+p+'.html'
        c=' class="on" aria-current="true"' if k==l else ''
        a+=f'<a{c} href="{h}" hreflang="{LANG[k][0]}" lang="{LANG[k][0]}">{im(f)}{n}</a>'
        if k==l: cf,cn=f,n
    v='<svg class="lgv" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
    return ('<!--lang--><div class="lgr">'+cta+f'<details class="lgx"><summary class="lgb" aria-label="{LBL[l]} – {cn}"><span class="lgi">{im(cf)}<span class="lgn">{cn}</span>{v}</span></summary><div class="lgm">{a}</div></details></div>'
        '<script>(function(){var d=document.querySelector("details.lgx");if(!d)return;'
        'document.addEventListener("click",function(e){if(!d.contains(e.target)){d.open=false}else if(e.target.closest("a.on")){e.preventDefault();d.open=false}},true);'
        'document.addEventListener("keydown",function(e){if(e.key==="Escape"&&d.open){d.open=false;d.querySelector("summary").focus()}});'
        'window.addEventListener("pageshow",function(){d.open=false})})();</script><!--/lang-->')
def ld(o,l,key=''):
    if isinstance(o,dict): return {a:ld(b,l,a) for a,b in o.items()}
    if isinstance(o,list): return [ld(b,l,key) for b in o]
    if not isinstance(o,str): return o
    if key=='inLanguage' and o=='ko-KR': return LANG[l][0]
    if o.startswith(SITE):
        if re.match(re.escape(SITE)+r'[a-z-]+\.html',o): return SITE+LANG[l][2]+o[len(SITE):]
        if key=='item' and o==SITE: return SITE+LANG[l][2]
        return o
    return tr(o,l) if K.search(o) else o
def gen(s,p,l):
    s=money(s,l); out=[]
    for t in TOK.split(s):
        if not t: continue
        if t.startswith('<script') and 'ld+json' in t[:60]:
            m=re.match(r'(<script[^>]*>)(.*)(</script>)$',t,re.S)
            t=m[1]+json.dumps(ld(json.loads(m[2]),l),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+m[3]
        elif t.startswith(('<!--','<style','<script')):
            t=re.sub(r'''(?<=['"])assets/''','../assets/',t)
        elif t[0]=='<':
            t=AT.sub(lambda m:f'{m[1]}="{esc(tr(m[2],l)).replace(chr(34),"&quot;")}"',t)
            t=re.sub(r'\b(src|href|poster|srcset|data-src)="assets/',r'\1="../assets/',t)
            t=re.sub(r'(srcset="[^"]*)',lambda m:m[1].replace(', assets/',', ../assets/').replace(',assets/',',../assets/'),t)
            t=t.replace('href="ai-video.html"','href="../ai-video.html"')
        elif K.search(t):
            a=t[:len(t)-len(t.lstrip())]; b=t[len(t.rstrip()):]
            t=a+esc(tr(t,l))+b
        out.append(t)
    s=''.join(out)
    s=s.replace('<html lang="ko">',f'<html lang="{LANG[l][0]}">',1)
    s=s.replace(f'<link rel="canonical" href="{url(p,"ko")}">',f'<link rel="canonical" href="{url(p,l)}">')
    s=s.replace(f'<meta property="og:url" content="{url(p,"ko")}">',f'<meta property="og:url" content="{url(p,l)}">')
    s=s.replace('content="ko_KR"',f'content="{LANG[l][1]}"')
    assert url(p,l)+'"' in s and LANG[l][1] in s,p
    return s
for p in P:
    f=R+p+'.html'; s=open(f,encoding='utf-8',newline='').read()
    # 한국어 페이지: 언어 연결 표시와 국기 버튼(여러 번 실행해도 같다)
    s=re.sub(r'<link rel="alternate" hreflang="[^>]*>','',s)
    c=f'<link rel="canonical" href="{url(p,"ko")}">'; assert s.count(c)==1,p
    s=s.replace(c,c+alts(p))
    s=re.sub(r'<!--lang-->.*?(<a href="contact\.html" class="btn-sm">[^<]*</a>).*?<!--/lang-->',r'\1',s,flags=re.S)
    b='<a href="contact.html" class="btn-sm">스튜디오 문의</a>'; assert s.count(b)==1,p
    ko=s.replace(b,switch(p,'ko',b))
    open(f,'w',encoding='utf-8',newline='').write(ko)
    for l in('en','zh'):
        g=gen(s,p,l)
        m=re.search(r'<a href="contact\.html" class="btn-sm">[^<]*</a>',g)
        g=g[:m.start()]+switch(p,l,m[0])+g[m.end():]
        os.makedirs(R+l,exist_ok=True); open(R+l+'/'+p+'.html','w',encoding='utf-8',newline='').write(g)
if miss:
    print('번역이 없는 문장',len(miss)); [print(' -',x) for x in sorted(miss)]; sys.exit(1)
print('완료: en/ zh/ 각',len(P),'쪽')
