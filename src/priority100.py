"""0.3 | score evidence in the reviewed, synthetic two-visit dataset."""
import re
from engine import evaluate as extract
# family, inspection workload for current condition, area-change weight, possible change cap, question
PROFILES={
 '도막 박리':('보호층 열화',5,10,10,'도막 결손 범위와 모재 손상을 구분'),
 '외장재 이격':('보호층 열화',5,10,10,'이음 상태와 실제 수분 유입 경로 대조'),
 '수분 유입 흔적':('수분·변색 징후',10,10,10,'유입 경로 및 보온 내부 확인 범위 대조'),
 '보온재 젖음':('수분·변색 징후',15,10,10,'젖은 구간과 모재 노출 검사 범위 대조'),
 '변색 흔적':('수분·변색 징후',5,10,10,'변색과 재질 손상을 구분'),
 '녹물 자국':('수분·변색 징후',10,10,10,'녹물 발생원과 유하 경로 확인'),
 '침전물 부착':('침전물',10,10,10,'침전물 아래 모재 확인 범위 대조'),
 '풀림 흔적':('진동·지지',10,10,10,'체결 상태와 접촉 변화 확인'),
 '진동 징후':('진동·지지',20,0,20,'동일 운전점의 진동 이력과 분기부 지시 확인'),
 '마모 의심':('침식·마모 징후',10,10,10,'접촉 또는 유동 방향과 손실 여부 확인'),
 '침식 흔적':('침식·마모 징후',15,10,10,'흔적 방향과 실제 두께 분포 대조'),
 '내면 부식':('내·외면 부식',25,15,30,'내면 손상의 깊이와 분포 확인'),
 '외면 부식':('내·외면 부식',25,15,30,'외관 범위와 실제 두께 손실 구분'),
 '전면 감육':('전면 감육',30,15,30,'두께 분포의 대표성과 국부 최소점 대조'),
 '국부 감육':('국부 감육',35,20,30,'최소점 주변 두께 분포와 손상 길이 대조'),
 '표면 피팅':('피팅',35,20,30,'최대 깊이, 군집, 주변 잔존두께 확인')}
BANDS=[(80,'A','최우선'),(60,'B','우선'),(40,'C','집중'),(20,'D','일반'),(0,'E','기록')]
def grade(n):
    return next(code for threshold,code,_ in BANDS if n>=threshold)
# Explicit, local component catalogue. Unmapped locations are not scored.
LOCATION={
 15:'노즐|목부|분기|접속부|접합부|뿌리|티 |엘보|주입점|혼합부|주입관|루트 밸브|애뉼러|축소관|관판|튜브 입구',
 10:'저점|하부|하단|바닥|지지|드레인|액면|헤드|입구|배출구|가이드|막음 플랜지|보온 끝단|유량계 후단|체크밸브 후단|밸브 V4|리듀서|최하단|맞은편|분할판',
 5:'동체|직관|루프|이음|커버|차단밸브|브래킷|바이패스|스커트'}
LWHY={15:'형상 전환·접합·주입 또는 경계 상세 대조',10:'체류·접촉·형상·접근 범위 대조',5:'기본 위치 또는 부속 상세 대조'}
def location(point):
    for value,pattern in LOCATION.items():
        m=re.search(pattern,point)
        if m:return value,m.group().strip()+' / '+LWHY[value]
    return '?','위치 사전 대조 필요'
def evaluate(row):
    base=extract(row)
    d={k:v for k,v in base.items() if k not in ('A','B','C','버전','확정점수','최소점수')}
    d.update(버전='0.3',기존4점=base['확정점수'] or ('최소 '+str(base['최소점수']) if base['최소점수'] else ''),기존상태=base['상태'],
             관찰군=PROFILES[base['현상']][0] if base['현상'] in PROFILES else '기타·미분류',
             S='',P='',L='',R='',현재판단='',진행판단='',위치판단='',반복판단='',확정점수='',하한='',상한='',등급='',잠재우선='아니오',등급변경='')
    if not base['A']:return d
    name=base['현상']
    group,s,area,cap,question=PROFILES[name]
    t=row['금회소견']
    b,c=base['B'],base['C']
    detail={'국부 감육':'복수 감육부 연결 확인','표면 피팅':'피트 군집 확인'}.get(name)
    def affirmed(phrase):
        return phrase and bool(re.search(r'(?:^|[.。]\s*)'+re.escape(phrase)+r'[.。](?:\s|$)',t))
    complex_shape=affirmed(detail)
    if complex_shape:s=40
    l,location_reason=location(row['부위'])
    repeat='?' if b=='?' else 15*b
    # Highest single approved progression cue wins. Do not sum area & depth.
    depth={'표면 피팅':'동일 피트 최대 깊이 증가 확인','국부 감육':'동일점 잔존두께 감소 확인',
           '전면 감육':'동일점 잔존두께 감소 확인','내면 부식':'동일점 잔존두께 감소 확인','외면 부식':'동일점 잔존두께 감소 확인'}.get(name)
    valid= b==1 and row['비교검토']=='비교 승인' and not re.search('판단 불가|비교 불가|측정 오차 미검토|기준점 불일치',t)
    p='?'
    why='비교 자료 또는 기전별 진행 근거 부족'
    deep=affirmed(depth)
    if b==0 and not deep and not re.search('범위 확대 확인|진동 증가 확인',t):
        p,why=0,'최초 관찰로 진행 가점 비대상'
    elif valid:
        if c==0 and not deep:
            p,why=0,'유의한 변화 없음'
        elif '유의한 변화 없음' not in t:
            if deep:
                p,why=30,depth
            elif c==1 and name=='진동 징후' and '동일 운전조건의 기록 대조 결과 진동 증가 확인' in t:
                p,why=20,'동일 운전조건의 진동 증가'
            elif c==1 and area and '범위 확대 확인' in t:
                p,why=area,'범위 확대 / '+group+' (깊이 변화와 구분)'
    vals=[s,p,l,repeat]
    low=sum(n for n in vals if n!='?')
    high=low+sum(maximum for n,maximum in zip(vals,[40,cap,15,15]) if n=='?')
    complete='?' not in vals
    d.update(S=s,P=p,L=l,R=repeat,현재판단=base['현재근거']+(' · '+detail if complex_shape else '')+' / '+question,진행판단=why,
             위치판단=location_reason,반복판단=base['반복근거'],확정점수=low if complete else '',하한=low,상한=high,
             등급=grade(low) if complete else grade(low)+'~'+grade(high) if grade(low)!=grade(high) else grade(low)+' 범위',
             잠재우선='예' if low<60<=high else '아니오')
    d['상태']='우선 검토' if low>=60 else '자료 보완' if not complete else '일반 검토'
    d['등급변경']='기존 우선 재검토' if base['상태']=='우선 검토' and low<60 else '신규 우선' if base['상태']!='우선 검토' and low>=60 else '유지'
    messages=[base['확인사항']]
    if not complete:
        d['자료보완']='예'
        if l=='?':messages.append('위치 검토')
        if p=='?' and c!='?':messages.append('진행 근거 대조')
    if d['잠재우선']=='예':messages.append('60점 경계 확인')
    if d['등급변경']=='기존 우선 재검토':messages.append('기존 우선 건 유지 여부 별도 검토')
    d['확인사항']=' / '.join(messages)
    return d

