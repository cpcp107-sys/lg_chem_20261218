"""Build synthetic Korean inspection pairs. Not actual plant data."""
import csv
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parent
# type, material/location, service, observed phrases, comparison fixture mode
DATA="""IP|보온 공정배관|탄소강|온수 순환
S03 하부 6시|수분 유입 흔적|r
E02 엘보 외호|외면 부식|w
수직관 보온 끝단|외장재 이격|n
밸브 V4 인접부|국부 감육|s
지지링 하부|도막 박리|w
용접부 W6|균열 의심|!
보온 이음 J7|보온재 젖음|u
리듀서 하단|표면 피팅|p
가이드 G9 뒤편|접근 불가|x
플랜지 F10|누설 흔적 없음|z
DL|정체 분기관|탄소강|세정수
막음 플랜지 직전|내면 부식|s
드레인 D2 저점|국부 감육|w
차단밸브 전단|침전물 부착|n
수평관 바닥|표면 피팅|r
벤트 V5 뿌리|균열 의심|!
분기 티 T6 하부|녹물 자국|u
예비 노즐 끝단|내면 부식|d
바이패스 B8|도막 박리|s
분기관 하부 C9|국부 감육|m
드레인 캡|누설 흔적 없음|z
IN|약품 주입 배관|스테인리스강|중화제 주입
주입점 하류 C01|국부 감육|w
주입 노즐 뿌리|침전물 부착|s
혼합부 3시|표면 피팅|n
주입관 접속부|누설 의심|!
하류 첫 엘보|내면 부식|r
체크밸브 후단|변색 흔적|u
주입관 끝단|침식 흔적|p
티 맞은편 모재|국부 감육|s
주입구 내벽|내부 미확인|x
하류 직관 C10|침전물 부착|w
EL|슬러리 이송 배관|탄소강|고형분 이송
첫 엘보 외호|국부 감육|w
축소관 목부|침식 흔적|r
수평관 바닥|내면 부식|s
유량계 후단|마모 의심|n
플랜지 하부|현재 누설|!
두 번째 엘보|국부 감육|m
분기 티 충돌면|표면 피팅|p
저점 C08|침전물 부착|s
드레인 접속부|외면 부식|u
수직관 전환부|이상 없음|z
SB|소구경 분기배관|탄소강|펌프 토출 계장 분기
루트 밸브 지지부|진동 징후|w
소켓 용접부 W2|균열 의심|!
압력계 분기 뿌리|도막 박리|s
브래킷 체결부|풀림 흔적|n
드레인 D5 접속부|외면 부식|r
벤트 V6 하부|녹물 자국|d
나사 이음부|누설 흔적 없음|z
계기 분기관 하부|표면 피팅|u
배관 클램프 접촉부|마모 의심|p
분기관 목부|국부 감육|s
V|압력용기|탄소강|기액 분리
N2 노즐 외면|외면 부식|w
하부 헤드 6시|국부 감육|s
액면 경계부|표면 피팅|r
맨홀 M1 목부|녹물 자국|n
새들 접촉부|접근 불가|x
동체 종용접부|균열 의심|!
드레인 노즐 내면|침전물 부착|u
상부 헤드 외면|도막 박리|w
동체 C09|전면 감육|s
안장판 가장자리|외면 부식|p
E|다관식 열교환기|탄소강|냉각수 열교환
채널 하부|표면 피팅|w
셸 입구 N2|국부 감육|r
채널 커버 내면|침전물 부착|s
관판 수실측|내면 부식|n
튜브 입구 5열|침식 흔적|u
셸 플랜지|누설 의심|!
셸 보온 끝단|보온재 젖음|d
채널 분할판 인접부|표면 피팅|m
셸 저점 C09|전면 감육|s
관판 덮개 뒤|내부 미확인|x
T|증류탑|탄소강|탄화수소 분리
탑정 노즐 N1|내면 부식|w
환류 입구 맞은편|침식 흔적|s
맨홀 M3 하부|도막 박리|n
동체 4단 외장재|외장재 이격|r
탑저 액면부|표면 피팅|u
스커트 점검구|녹물 자국|s
상부 원주용접부|균열 의심|!
트레이 지지링 인접 동체|국부 감육|p
탑저 드레인 목부|내면 부식|m
동체 10단|이상 없음|z
R|교반 반응기|스테인리스강|회분식 반응
원료 주입 노즐|표면 피팅|w
하부 헤드 내면|침전물 부착|r
교반축 노즐 접합부|진동 징후|u
재킷 입구 목부|내면 부식|s
배출구 모재|국부 감육|n
상부 헤드 용접부|균열 의심|!
동체 액면 경계|변색 흔적|s
재킷 가림 구간|접근 불가|x
배플 인접 동체|침식 흔적|p
보온 끝단|보온재 젖음|d
TK|지상 상압 저장탱크|탄소강|상압 유류 저장
바닥판 A01|표면 피팅|w
최하단 동체 6시|전면 감육|s
루프 배수부|도막 박리|n
애뉼러 판 외단|외면 부식|r
셸-바닥 접합부|누설 의심|!
유입 노즐 하부|국부 감육|u
바닥판 B07|침전물 부착|s
동체 2단 바람막이 아래|녹물 자국|d
맨홀 보강판 외측|외면 부식|p
바닥판 C10|내부 미확인|x"""
def create():
    records=[]
    for line in DATA.splitlines():
        fields=line.split('|')
        if len(fields)==4:
            prefix,kind,mat,service=fields
            i=0
            continue
        loc,obs,mode=fields
        i+=1
        tag=f'{prefix}-{100+i}'
        uid='SIM-'+tag
        day=date(2026,12,i)
        old=date(2025,8,i)
        oldid=uid+'-A'
        prior=f'{loc} {obs} 확인.'
        review='모의 확인'
        same='동일'
        compare='미확인'
        curr=f'{loc}에서 {obs} 확인.'
        if mode=='w':
            prior=f'{loc} {obs} 확인. 지시 범위 약 {20+i} × 15 mm.'
            if obs=='진동 징후':
                prior=f'{loc} 진동 징후 확인.'
                curr+=' 동일 운전조건의 기록 대조 결과 진동 증가 확인.'
            else:
                curr+=f' 지시 범위 약 {40+i} × 25 mm. 동일 기준점 대조 결과 범위 확대 확인.'
            compare='비교 승인'
        elif mode=='s':
            curr+=' 전회와 비교해 유의한 변화 없음.'
            compare='비교 승인'
        elif mode=='r': curr+=' 전회 촬영 범위가 달라 진전 여부 판단 불가.'
        elif mode=='n':
            prior=f'{loc} 해당 현상 없음.'
            curr+=' 전회 미관찰, 금회 처음 기록.'
        elif mode=='m':
            same='위치 불일치'
            prior=f'인접점에서 {obs} 확인.'
            curr+=' 전회 측정점과 일치하지 않음.'
        elif mode=='d':
            curr=f'전회 기록 인용: {loc} {obs} 확인. 금회 접근 불가.'
        elif mode=='x':
            prior=f'{loc} 외관 특이사항 없음.'
            curr=f'{loc} {obs}. 가림 구간 평가 보류.'
        elif mode=='!':
            prior=f'{loc} 외관 특이사항 없음.'
            curr=f'{loc} {obs}. 현장 담당자 확인 필요.'
            review='미승인'
        elif mode=='z':
            prior=f'{loc} 외관 특이사항 없음.'
            curr=f'{loc} 가시 범위에서 {obs}.'
        elif mode=='u':
            prior=oldid=old=''
            same='자료 없음'
        elif mode=='p': review='미승인'
        if prefix=='IP' and i==3: curr='수직관 보온 끝단 함석 벌어짐 확인. 전회 미관찰, 금회 처음 기록.'
        if prefix=='V' and i==2: curr='하부 헤드 6시 국소 감육 확인. 두께 매핑 범위 내 전회 대비 유의한 변화 없음.'
        if prefix=='SB' and i==3: curr='압력계 분기 뿌리 도장 벗겨짐 확인. 전회 대비 유의한 변화 없음.'
        if prefix=='IN' and i==3: curr='혼합부 3시 표면 피팅 확인. 금회 처음 기록. 국부 군집 여부 확인 요청.'
        if prefix=='IP' and i==1: curr='S03 하부 6시 외장재 이음부에 수분 유입 흔적 확인. 누설 흔적 없음. 보온 내부 미확인.'
        if prefix=='EL' and i==1: curr+=' UT 격자 매핑 최솟값 6.8 mm. 승인 요구두께 자료 미첨부.'
        if prefix=='V' and i==1: curr+=' 노즐 목부와 보강판 경계를 사진에 표시함.'
        records.append(dict(자료구분='가상',공장='모의'+('ABCD'[(i-1)%4]),유형=kind,TAG=tag,재질가정=mat,서비스가정=service,부위=loc,전회ID=oldid,전회일=old,전회소견=prior,금회ID=uid+'-B',검사일=day,금회소견=curr,사진참조=uid+'-P1(가상)',동일위치=same,비교검토=compare,검토상태=review,검토자='모의검토자' if review=='모의 확인' else '',담당='배관 담당' if len(prefix)==2 and prefix!='TK' else '장치 담당',검토기한='' if mode in ('z','!') else f'2026-12-{13+(i*3+len(records)//10)%17:02}'))
    with (ROOT/'01_가상검사소견.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0])
        w.writeheader()
        w.writerows(records)
if __name__=='__main__': create()

