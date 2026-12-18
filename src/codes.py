"""Reference routes for engineering review, not acceptance criteria."""
URL=["https://www.api.org/products-and-services/standards/important-standards-announcements/570-574-tradepress","https://www.api.org/products-and-services/standards/important-standards-announcements/standard510","https://www.api.org/~/media/misg/mechanical%20integrity%20standards.pdf","https://www.asme.org/codes-standards/find-codes-standards/b31-3-process-piping","https://www.asme.org/codes-standards/find-codes-standards/bpvc-viii-1-bpvc-section-viii-rules-construction-pressure-vessels-division-1","https://www.asme.org/learning-development/find-course/api-579-1-asme-ffs-1-fitness-service-evaluation-%281%29","https://www.api.org/~/media/files/oil-and-natural-gas/refining/process%20safety/mechanical_integrity_standards_2019.pdf#page=20","https://asmenormdoc.com/wp-content/preview/b3d2db08e8cc41c040a3853baa4ee634.pdf#page=76","https://www.api.org/-/media/files/certification/icp/icp-certification-programs/570/2026%20files/feburary%202026_570_bok_final.pdf#page=2","https://www.api.org/~/media/files/certification/icp/icp-certification-programs/510/510_bok_20190306_september%202019.pdf#page=3"]
LABEL=['API 570 / RP 574','API 510','API 572·575·650·653 범위 안내','ASME B31.3','ASME BPVC VIII-1','ASME FFS 교육 범위','API RP 571 개요','FFS 2021 표 2.1 미리보기(비공식 사본)','배관 조항 참조표','압력용기 조항 참조표']
URL.extend(['https://www.asme.org/getmedia/443f6b0a-4e45-4a12-8f83-3230fa92306a/35832.pdf#page=5','https://www.api.org/-/media/files/certification/icp/icp-certification-programs/653/2026%20files/march%202026_653_bok_final.pdf#page=4'])
LABEL.extend(['ASME 2013 목차(노즐)','탱크 조항 참조표'])
# Scope hypothesis, engineering checks, required evidence
GUIDE={
'IP':('보온재 하부 부식 가능성','외장재 이음과 물 유입 경로를 도면에 표시한다. 젖음과 모재 손상을 분리한다. 운전 온도 이력, 재질, 보온 제거 확인 범위를 대조한다.','보온 사양, 배관 등각도, 노출부 표면 기록, 원주 방향 두께 지도'),
'DL':('정체부의 침전물 하부 국부 손상 가능성','실제 유동과 차단 경계, 저점의 수분 체류 여부를 확인한다. 본관과 분기관 측정점을 구분한다.','밸브 운전 이력, 경사와 저점 도면, 내부 관찰 범위, 위치별 두께'),
'IN':('약품 혼합부 국부 부식 또는 충돌 손상 가능성','주입관 돌출 방향, 혼합 구간과 유체 조건을 대조한다. 분기 자체와 맞은편 모재의 손상 범위를 나눈다.','주입 노즐 상세, 약품 농도·온도 이력, 하류 원주별 측정 기록'),
'EL':('고형분 충돌 또는 침식·부식 가능성','엘보 내·외호, 단면 전환부와 직관의 위치를 분리한다. 입자와 유동 방향, 최소점 주변 두께 분포를 확인한다.','엘보 형상, 고형분·유량 이력, UT 격자와 교정 자료, 부품별 요구두께'),
'SB':('진동 피로 또는 접촉 손상 가능성','지지 간격과 질량 집중부를 확인한다. 동일 운전조건의 진동 데이터와 접합부 표면 지시를 대조한다. 진동만으로 균열을 확정하지 않는다.','분기 상세도, 지지대 변동 이력, 진동 원자료, 용접부 검사 기록'),
'V':('노즐·동체·헤드의 국부 손상 가능성','노즐 목, 보강판, 용접부와 동체의 경계를 구분한다. 외력과 불연속부 인접 여부를 도면으로 확인한다.','제작도, 명판, 설계 압력·온도, 재질, 이음효율, 부위별 두께 분포'),
'E':('수실·관판·튜브의 유체 접촉 손상 가능성','셸측과 튜브측을 구분한다. 관판 접합부와 튜브 지시를 따로 대조하고 양측 압력차와 유체 혼입 가능성을 검토한다.','열교환기 자료표, 양측 설계 조건, 튜브 배열도, 검사 범위·막음 이력'),
'T':('탑정 응축 또는 액면·지지부 손상 가능성','높이와 단 번호를 고정한다. 환류·응축 위치와 검사 지시를 대조하고 내장물과 압력경계 손상을 구분한다.','단별 도면, 응축 조건, 액면 이력, 동체별 두께 및 지지부 상세'),
'R':('반복 운전, 혼합 또는 재킷 경계의 손상 가능성','본체와 재킷의 압력경계를 나눈다. 배치별 온도 변동, 교반 하중과 손상 위치의 관계를 검토한다.','배치 이력, 재킷 차압, 교반축 하중, 용접부 상세와 재질 증명'),
'TK':('바닥판·하부 동체의 국부 손상 또는 외부 열화 가능성','탱크 건조 규격과 저장 조건을 확인한다. 바닥판 상·하면, 동체 코스, 지붕을 구분하고 침하 기록을 별도로 본다.','API 650 건조 기록, 판 배치도, 부식 지도, 침하 측량, 액위와 비중')}
def route(r):
    kind=r['TAG'].split('-')[0]
    loc=r['부위']
    idea,check,proof=GUIDE[kind]
    if kind=='TK':
        code='API 653 / RP 575 · 건조 API 650 가정'
        clause='API 653에서 해당 구성품의 사용 중 평가 범위 확인. 바닥판·동체·지붕 기준을 서로 전용하지 않는다.'
        links=[2]
        if '동체' in loc:
            clause='API 653 §4.3 동체 검토 후보. 부식부 최소·평균 두께, 평가 길이, 액주 높이와 이음효율을 대조한다. 바닥판에는 적용하지 않는다.'
            links.append(11)
    elif kind in ('V','E','R','T'):
        code='API 510 / RP 572 · ASME VIII-1 가정'
        clause='내압 원통 동체는 UG-27, 성형 헤드는 UG-32의 적용 조건부터 확인한다. 노즐·개구부·관판·재킷에는 해당 구성품별 검토가 필요하다.'
        links=[1,2,4,9]
        if '노즐' in loc or '목부' in loc:
            clause='노즐 목 두께는 UG-45, 동체·성형 헤드 개구부 보강은 UG-37 적용 여부를 구분한다. 목부 두께 하나로 보강 여유를 판단하지 않는다.'
            links.append(10)
        elif '헤드' in loc:
            clause='성형 헤드는 UG-32 적용 조건과 실제 헤드 형상, 곡률, 설계 차압 및 접합부 위치를 대조한다. 동체 식을 전용하지 않는다.'
    else:
        code='API 570 / RP 574 · ASME B31.3 가정'
        clause='내압 직관 두께 검토는 B31.3 304.1.1~304.1.2 적용 조건 확인. 곡관·분기·접합부에는 직관식만으로 판정하지 않는다.'
        links=[0,3,8]
    name=r['현상']
    if name=='긴급 문구 검토':
        ffs='균열형 결함 여부 확인 후 Part 9 적용성 검토. 지시 방향·길이·깊이와 재료 인성 자료 필요.' if '균열' in r['금회소견'] else '누설 위치·매체·현재 상태부터 확인. 누설 문구로 결함 형태를 단정하거나 FFS 판정을 내리지 않는다.'
    elif name=='표면 피팅':
        ffs='피팅으로 확인된 경우 Part 6 후보. 최대 깊이, 밀도, 군집 및 주변 잔존두께 확인.'
    elif name=='국부 감육':
        ffs='국부 금속 손실이면 Part 5 후보. 길이·폭, 축·원주 방향 두께 프로파일, 인근 구조 불연속부 거리 확인.'
    elif name=='전면 감육':
        ffs='일반 금속 손실이면 Part 4 후보. 측정 범위, 두께 분포와 국부 최소점의 대표성 확인.'
    elif name in ['외면 부식','내면 부식']:
        ffs='손실 분포를 확인한 뒤 일반 손실 Part 4, 국부 손실 Part 5, 피팅 Part 6을 구분한다. 외관만으로 선택 보류.'
    else:
        ffs='손상 형태 미확정. 기존 검사 범위와 지시의 실재 여부 확인 전 FFS 경로 선정 보류.'
    if name in ('부정 소견','관찰 범위 내 부정','미분류'):
        idea='현재 손상 근거 부족. '+idea+' (설비 차원의 확인 후보).'
    if '균열' in r['금회소견']:
        idea='현재 균열 의심 문구. 균열 확정 및 발생 원인은 미판정.'
        check='지시가 모재·용접금속·열영향부 중 어디에 걸치는지, 표면 개구 여부와 검사법의 한계를 확인한다. '+check
    elif name=='긴급 문구 검토':
        idea='현재 누설 관련 문구. 유체와 발생 위치, 접합부·모재 구분 필요.'
        check='현장 절차에 따른 보고 및 통제 기록을 먼저 확인한다. '+check
    elif name in ('보온재 젖음','외장재 이격','수분 유입 흔적','도막 박리','녹물 자국'):
        idea='외부 보호 기능 저하 또는 외면 열화 가능성. 모재 손상 여부 별도 확인.'
        check='표면 징후와 그 아래 모재의 실제 확인 범위를 분리한다. '+check
    elif name in ('침전물 부착','변색 흔적'):
        check='부착물 또는 변색 원인과 하부 표면의 확인 가능 범위를 구별한다. '+check
    return dict(검토코드=code,적용범위=clause,검토가설=idea,기술검토=check,필요자료=proof,FFS후보=ffs,출처번호=','.join(map(str,links+[6,5,7])))

