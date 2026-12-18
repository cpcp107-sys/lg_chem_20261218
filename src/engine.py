"""InspectionLab 0.2. Korean demo grammar only. No automatic plant decisions."""
import re
from datetime import date
from calendar import monthrange

# Conservative whitelist of supported observations and synonyms
TERMS={
 '수분 유입 흔적':(1,r'수분 유입 흔적|빗물 유입 흔적'),
 '도막 박리':(1,r'도막 박리|도장 벗겨짐'),
 '보온재 젖음':(1,r'보온재 젖음|보온재 습윤'),
 '외장재 이격':(1,r'외장재 이격|함석 벌어짐'),
 '녹물 자국':(1,r'녹물 자국'), '침전물 부착':(1,r'침전물 부착|퇴적물 부착'),
 '변색 흔적':(1,r'변색 흔적'), '침식 흔적':(1,r'침식 흔적'),
 '마모 의심':(1,r'마모 의심'), '진동 징후':(1,r'진동 징후'), '풀림 흔적':(1,r'풀림 흔적'),
 '국부 감육':(2,r'국부 감육|국소 감육'), '전면 감육':(2,r'전면 감육|전반 감육'),
 '내면 부식':(2,r'내면 부식|내부 부식'), '외면 부식':(2,r'외면 부식|외부 부식'),
 '표면 피팅':(2,r'표면 피팅|공식 손상')}
ALERT=r'누설|누출|균열|크랙|crack|leak|분출|핀홀|허용치 미달|요구두께 미만'
def clean(t):
    return re.sub(r'\s+',' ',t).strip()
def active(t):
    # A supported quote is delimited by a full stop; retain current text.
    return re.sub(r'전회 기록 인용[:：][^.。]*[.。](?=\s*금회)', '',clean(t)).strip()
def urgent(t):
    t=active(t)
    t=re.sub(r'(?:누설|누출|균열)(?: 흔적)? (?:없음|없다)(?=[.,。\s]|$)','',t)
    return re.search(ALERT,t,re.I)
def candidates(t):
    return [(key,weight,match.group()) for key,(weight,pat) in TERMS.items()
            for match in re.finditer('(?:'+pat+') 확인',clean(t))]
def cutoff(d):
    return d.replace(year=d.year-2,day=min(d.day,monthrange(d.year-2,d.month)[1]))
def evaluate(row):
    r=row
    t=active(r['금회소견'])
    old=clean(r['전회소견'])
    d=dict(현상='미분류',A='',B='',C='',확정점수='',최소점수='',상태='',자료보완='아니오',현재근거='',반복근거='',악화근거='',확인사항='',버전='0.2')
    def end(state,reason,gap=False):
        d.update(상태=state,확인사항=reason,자료보완='예' if gap else '아니오')
        return d
    hit=urgent(t)
    if hit:
        d.update(현상='긴급 문구 검토',현재근거=(re.search(r'현재 누설|누설 의심|균열 의심',t) or hit).group())
        return end('현장 확인','채점 보류. 현재 여부를 즉시 확인하고 현장 보고 절차 적용. 자동 신고 없음.')
    hits=candidates(t)
    if not all(r[k].strip() for k in ['TAG','부위','검사일','금회ID','공장','유형']):
        return end('자료 보완','설비 식별 또는 검사일 누락',True)
    if len(hits)>1 or (hits and re.search(r'보수 후|미발견|오판|의심만|확인하지|접근 불가|확인 여부|확인 필요|전회.{0,20}확인[.] 금회',t)) or re.search(r'확인(?:되지| 불가| 안| 못| 취소|되지 않)|오인|판독 불가|기록 인용|정정|철회|확인 아님|확인되지|과거|보수 완료',t):
        return end('자료 보완','관찰 분리 또는 시점·부정 범위 대조',True)
    if hits:
        d['현상'],a,d['현재근거']=hits[0]
    if r['검토상태']!='모의 확인' or not r['검토자'].strip() or r['자료구분']!='가상':
        return end('승인 대기','검사자가 위치와 원문을 검토할 것. 이 버전은 가상 자료 전용.')
    if not hits:
        if t in [r['부위']+' 가시 범위에서 '+x+'.' for x in ('누설 흔적 없음','이상 없음')]:
            d.update(현상='관찰 범위 내 부정',현재근거=t)
            return end('부정 소견','확인한 범위에 한정. 다른 손상과 미검사 범위는 별도 확인.')
        return end('자료 보완','유효한 금회 관찰 없음. 접근성·인용·미분류 문구 확인.',True)
    if r['부위'] not in t or re.search('추정|가능성|재확인 필요|의심됨|미검증|비교 불가.*확대 확인',t):
        return end('자료 보완','위치 또는 확정 표현 재확인',True)
    try:
        now=date.fromisoformat(r['검사일'])
        before=date.fromisoformat(r['전회일']) if r['전회일'] else None
    except ValueError:
        return end('자료 보완','날짜 형식 확인',True)
    if before and before>=now or (r['전회ID'] and r['전회ID']==r['금회ID']):
        return end('자료 보완','검사차수 중복 또는 일자 역전',True)
    d['A']=a
    b=c=None
    d['반복근거']='전회 원문·독립 차수·24개월·동일 부위 중 미충족 항목 확인'
    d['악화근거']='비교 승인 또는 추세 표현 부족'
    prev=candidates(old)
    pair=(before and cutoff(now)<=before<now and r['전회ID'].strip()
          and r['전회ID']!=r['금회ID'] and r['동일위치']=='동일' and r['부위'] in old)
    if pair and len(prev)==1 and prev[0][0]==d['현상'] and not re.search('미확인|확인 불가|확인되지|복사|의심됨|보수 완료|인용|정정',old):
        b=1
        d['반복근거']=r['전회ID']+' / '+prev[0][2]
        up=re.search('범위 확대 확인|진동 증가 확인',t)
        stable=re.search('유의한 변화 없음',t)
        if r['비교검토']=='비교 승인' and bool(up)!=bool(stable) and not re.search('판단 불가|비교 불가|확대 확인 안',t):
            c=int(bool(up))
            d['악화근거']=(up or stable).group()
    elif pair and old==r['부위']+' 해당 현상 없음.' and '금회 처음 기록' in t:
        b=c=0
        d['반복근거']='전회 해당 현상 없음, 금회 최초 관찰'
        d['악화근거']='첫 관찰은 기존 현상의 악화 가점 비대상'
    d.update(B=b if b!=None else '?',C=c if c!=None else '?')
    points=a+(b or 0)+(c or 0)
    missing=None in [b,c]
    d['최소점수' if missing else '확정점수']=points
    state='우선 검토' if points>=3 else '자료 보완' if missing else '일반 검토'
    msg=[]
    if b is None: msg.append('전회 동일 위치와 독립 기록 대조')
    if c is None: msg.append('비교 가능성과 변화 근거 확인')
    if '내부 미확인' in t: msg.append('내부 확인 범위 보완')
    if '요구두께 자료 미첨부' in t: msg.append('승인 요구두께 대조 필요')
    return end(state,' / '.join(msg) or '근거 자료 및 사내 기준 대조',bool(msg))

