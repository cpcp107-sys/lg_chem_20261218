"""python build.py -- refresh the synthetic demonstration from CSV."""
import csv, json, html, re, hashlib
from pathlib import Path
from collections import Counter
from datetime import date
from priority100 import evaluate,PROFILES,BANDS,LOCATION, LWHY
from codes import route, URL, LABEL, GUIDE
ROOT=Path(__file__).resolve().parent
ASOF='2026-12-18'
def esc(t):return html.escape(str(t),quote=True)
def put(name,text):
    (ROOT/name).write_text(text,encoding='utf-8')
def read():
    with (ROOT/'01_가상검사소견.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    seen=set()
    for r in rows:
        tag=r['TAG']
        if not re.fullmatch('[A-Z]{1,2}-[0-9]{3}',tag) or tag.split('-')[0] not in GUIDE or tag in seen:
            raise ValueError(f'이 시연의 입력은 TAG별 1개 포인트만 허용합니다. {tag}')
        if any(v is None or v.lstrip().startswith(('=','+','-','@')) for v in r.values()) or r['자료구분']!='가상':
            raise ValueError('지원 형식이 아닌 CSV입니다.')
        seen.add(tag)
        r.update(evaluate(r))
        r.update(route(r))
        r['기한초과']='예' if r['검토기한'] and date.fromisoformat(r['검토기한'])<date.fromisoformat(ASOF) else '아니오'
    return rows
def csvout(rows):
    with (ROOT/'02_평가결과.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
def report(raw):
    links=' '.join(f'<a href="{esc(URL[i])}">{LABEL[i]}</a>' for i in map(int,raw['출처번호'].split(',')))
    r={k:esc(v) if v!='' else '—' for k,v in raw.items()}
    score=(str(raw['확정점수'])+'점' if raw['확정점수'] else f"{raw['하한']}~{raw['상한']}점" if raw['하한']!='' else '비채점')
    def block(heading,pairs):
        return '<h3>'+heading+'</h3><dl>'+''.join('<dt>'+k+'</dt><dd>'+v+'</dd>' for k,v in pairs)+'</dl>'
    return f"""<article><small>INSPECTION LAB　/　모의 검사 검토서　/　{ASOF}</small>
    <h1>{r['TAG']}　{r['유형']}</h1><p>{r['공장']}　·　{r['부위']}　·　{r['재질가정']}　·　{r['서비스가정']}</p>
    <div class="summary"><strong>{r['상태']}　/　{score}</strong>　{r['확인사항']}</div>"""+block('01　관찰 근거',[
    ('금회 원문',f"{r['검사일']}　{r['금회ID']}<br>{r['금회소견']}"),
    ('전회 원문',f"{r['전회일']}　{r['전회ID']}<br>{r['전회소견']}"),
    ('자료 상태',f"사진 {r['사진참조']} (실물 없음)　/　위치 {r['동일위치']}　/　{r['비교검토']}")])+block('02　검토 점수 v0.3　/　100점 기준　'+r['등급'],[
    ('S　현재 소견',r['S']+' / 40　'+r['현재판단']),('P　진행',r['P']+' / 30　'+r['진행판단']),
    ('L　위치',r['L']+' / 15　'+r['위치판단']),('R　반복',r['R']+' / 15　'+r['반복판단']),
    ('검토 상태',r['검토상태']+'　'+r['검토자']+'　/　자료 보완 '+r['자료보완']+'　/　? 미상, — 비채점'),
    ('이전 4점 척도',r['기존4점']+'　'+r['기존상태']+'　/　'+r['등급변경'])])+block('03　코드별 엔지니어링 검토',[
    ('적용 가정',r['검토코드']+'<br>'+r['적용범위']),
    ('설비별 후보',r['검토가설']+' (원인 미확정)'),
    ('확인 질문',r['부위']+'의 실제 검사 범위는 어디까지인가? '+r['기술검토']),
    ('대조 자료',r['필요자료']),
    ('API 579-1 / ASME FFS-1',r['FFS후보']+' 구성품·손상·하중별 적용 제한과 채택판을 먼저 대조한다.')])+block('04　후속 검토 및 승인',[
    ('담당 / 검토기한',r['담당']+'　/　'+r['검토기한']+'　(모의 업무 기한, 검사 주기와 무관)'),
    ('종결 전 확인','원본·위치 대조, 미확인 범위 해소, 조치 증빙 및 책임자 승인 필요.'),
    ('기준서 승인','적용판 ______　사내 절차 ______　담당 검토 ______　승인일 ______'),
    ('참고 자료',links)])+"""<footer>가상 데이터로 만든 검토 초안. 코드 적합성, 보수·운전 여부 또는 검사 주기를 결정하지 않는다. 원 설계 코드와 채택판, 관할 기준 확인 필요.</footer></article>"""
def rules():
    names=''.join(f'<tr><td>{k}</td><td>{g}</td><td>{s}</td><td>{a if a else "비대상"}</td><td>{cap}</td><td>{q}</td></tr>' for k,(g,s,a,cap,q) in PROFILES.items())
    locs=''.join(f'<p><b>{v}점　{LWHY[v]}</b><br>{pattern.replace("|"," · ")}</p>' for v,pattern in LOCATION.items())
    return '<div class="scroll"><table><thead><tr><th>표준 표현</th><th>관찰군</th><th>S</th><th>범위 확대 P</th><th>P 상한</th><th>확인 대상</th></tr></thead><tbody>'+names+'</tbody></table></div><h3>위치 사전　/　15점부터 먼저 일치하는 한 항목</h3>'+locs
def main():
    rows=read()
    csvout(rows)
    (ROOT/'reports').mkdir(exist_ok=True)
    style=(ROOT/'style.css').read_text(encoding='utf-8-sig')
    for r in rows:
        body=report(r)
        t=r['TAG']
        put('reports/'+t+'.html',f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{t} | Risk Point</title><style>{style}</style><body class="paper"><nav><a href="../대시보드.html">← 대시보드</a><button onclick="print()">인쇄 / PDF 저장</button></nav>{body}</body></html>')
        r['report']=body
    page=(ROOT/'view.html').read_text(encoding='utf-8-sig')
    signature=hashlib.sha256((ROOT/'01_가상검사소견.csv').read_bytes()).hexdigest()
    search_ready=(ROOT/'vectors.json').is_file() and json.loads((ROOT/'vectors.json').read_text(encoding='utf8'))['checksum']==signature
    if not search_ready:
        page=page.replace('id="retrieval"', 'id="retrieval" disabled title="재색인 필요"')
    page=page.replace('<!--SIM-->',(ROOT/'simulation.html').read_text(encoding='utf-8-sig')).replace('/*SIM*/',(ROOT/'simulation.js').read_text(encoding='utf-8-sig'))
    page=page.replace('/*CAPS*/',json.dumps({k:v[3] for k,v in PROFILES.items()},ensure_ascii=False)).replace('/*ID*/',json.dumps(signature))
    style+='\n'+(ROOT/'simulation.css').read_text(encoding='utf-8-sig')
    put('대시보드.html',page.replace('/*STYLE*/',style).replace('<!--RULES-->',rules()).replace('/*DATA*/',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')).replace('AS_OF',ASOF))
    for i in (1,2):
        put(f'독립판정_{i}.html', f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=대시보드.html#review{i}"><title>검사자 {i}</title><a href="대시보드.html#review{i}">검사자 {i} 독립 판정 시작</a></html>')
    if (ROOT/'vectors.json').exists():
        import semantic
        if semantic.checksum()==json.loads(semantic.INDEX.read_text(encoding='utf8'))['checksum']:
            semantic.page()
        else:
            print('검색 색인은 별개입니다. 원본이 달라 재생성 필요')
    print(len(rows),Counter(r['상태'] for r in rows))
if __name__=='__main__': main()

