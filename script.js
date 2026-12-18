const sample=[["EMP004",100000,50000],["EMP005",0,50000],["EMP006",50000,0],["EMP010",50000,50000],["EMP011",50000,50000],["EMP015",50000,50000],["EMP016",50000,50000],["EMP017",50000,50000],["EMP019",100000,100000],["EMP025",50000,50000],["EMP027",50000,50000],["EMP028",50000,50000],["EMP030",50000,50000],["EMP037",0,50000],["EMP040",50000,50000],["EMP041",50000,50000],["EMP043",100000,50000],["EMP045",100000,100000],["EMP047",50000,50000],["EMP048",50000,50000],["EMP050",50000,50000],["EMP052",0,50000],["EMP053",50000,0],["EMP058",50000,50000],["EMP059",50000,50000],["EMP060",50000,50000],["EMP062",50000,50000],["EMP063",50000,50000],["EMP066",50000,50000],["EMP071",50000,50000],["EMP073",50000,50000],["EMP074",50000,50000],["EMP075",50000,50000],["EMP082",50000,50000],["EMP084",100000,150000],["EMP085",100000,100000],["EMP086",50000,50000],["EMP089",50000,50000],["EMP090",50000,50000],["EMP092",50000,50000],["EMP095",50000,50000],["EMP096",50000,50000],["EMP097",50000,50000],["EMP103",0,50000],["EMP104",50000,0],["EMP107",100000,100000],["EMP109",0,50000],["EMP113",50000,50000],["EMP115",50000,50000],["EMP120",50000,50000],["EMP121",50000,50000],["EMP124",100000,50000],["EMP126",50000,50000],["EMP129",50000,50000],["EMP135",100000,100000],["EMP136",50000,50000],["EMP139",50000,50000],["EMP142",100000,100000],["EMP144",50000,50000],["EMP149",50000,50000],["EMP152",0,50000],["EMP153",50000,0],["EMP157",50000,50000],["EMP163",50000,50000],["EMP164",100000,150000],["EMP168",50000,50000],["EMP170",100000,100000],["EMP172",50000,50000],["EMP174",50000,50000],["EMP182",50000,50000],["EMP184",50000,50000],["EMP187",50000,50000],["EMP191",50000,50000],["EMP196",50000,50000],["EMP202",0,50000],["EMP203",50000,0],["EMP205",100000,50000],["EMP206",50000,50000],["EMP208",50000,50000],["EMP212",50000,50000],["EMP214",50000,50000],["EMP219",50000,50000],["EMP220",50000,50000],["EMP222",50000,50000],["EMP224",100000,100000],["EMP226",50000,50000],["EMP233",50000,50000],["EMP238",50000,50000],["EMP241",50000,50000],["EMP245",50000,50000],["EMP247",50000,50000]];
const el=s=>document.querySelector(s), fmt=n=>n.toLocaleString('ko-KR');
function parse(text){
  text=text.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n').trimStart();
  const header=text.split('\n',1)[0], sep=header.includes('\t')?'\t':header.includes(';')?';':',';
  let quoted=false,closed=false,value='',row=[];
  const rows=[];
  for(let i=0;i<=text.length;i++){
    const ch=text[i]??'\n';
    if(quoted){
      if(ch!=='"')value+=ch;
      else if(text[i+1]==='"'){value+='"';i++}
      else {quoted=false;closed=true}
    }else if(ch===sep||ch==='\n'){
      row.push(value.trim());value='';closed=false;
      if(ch==='\n'){if(row.some(Boolean))rows.push(row);row=[]}
    }else if(closed||ch==='"'&&value!=='')throw Error('따옴표 형식을 확인하세요.');
    else if(ch==='"')quoted=true;
    else value+=ch;
  }
  if(quoted)throw Error('닫히지 않은 따옴표가 있습니다.');
  const names=(rows.shift()||[]).map(x=>x.replace(/\s|[（(]원[）)]/g,''));
  const [id,plan,draft,month]=['사번','지급예정액','지급초안액','기준월'].map(key=>{
    if(names.indexOf(key)!==names.lastIndexOf(key))throw Error(key+' 열이 중복됩니다.');
    return names.indexOf(key);
  });
  if(Math.min(id,plan,draft)<0)throw Error('사번, 지급예정액, 지급초안액 열 이름까지 포함해 주세요.');
  if(!rows.length)throw Error('데이터 행이 없습니다.');
  const seen=new Set(), totals=[0,0];
  let period='기준월 미지정';
  const data=rows.map((r,i)=>{
    const fail=msg=>{throw Error((i+2)+'행 · '+msg)};
    if(r.length!==names.length)fail('열 개수가 맞지 않습니다.');
    if(!r[id]||seen.has(r[id]))fail('사번이 비어 있거나 중복됩니다.');
    seen.add(r[id]);
    if(month>=0){
      const m=r[month].match(/^(\d{4})(?:[-./]|년\s*)?(0?[1-9]|1[012])월?$/);
      if(!m)fail('기준월을 2026-11 형식으로 입력하세요.');
      const label=m[1]+'년 '+Number(m[2])+'월';
      if(i&&period!==label)fail('한 달치 자료만 넣어 주세요.');
      period=label;
    }
    const amounts=[plan,draft].map((col,j)=>{
      const s=r[col].replace(/^[₩￦]\s*|\s*원$/g,'');
      if(!/^[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.0+)?$/.test(s))fail(names[col]+'을 원 단위 숫자로 입력하세요.');
      const v=Number(s.replace(/,/g,''));
      totals[j]+=v;
      if(!Number.isSafeInteger(v)||!Number.isSafeInteger(totals[j]))fail('금액이 너무 큽니다.');
      return v;
    });
    return [r[id],...amounts];
  });
  return {data,period};
}
function displayData(data,period,source){
  const n=data.length,sum=i=>data.reduce((a,r)=>a+r[i],0);
  data.sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'ko'));
  document.title=period+' | 수당 대시보드';
  el('#period').textContent=period;
  el('footer').textContent='자료 출처 · '+source;
  el('#cards').innerHTML=[['지급초안액 총합',sum(2),'원'],['지급예정액 총합',sum(1),'원'],['전체 사원',n,'명'],['지급초안액 0원 초과',data.filter(r=>r[2]>0).length,'명']].map(([t,v,u])=>'<section>'+t+'<strong>'+fmt(v)+'<small>'+u+'</small></strong></section>').join('');
  const counts=new Map();
  for(const [,v] of data)counts.set(v,(counts.get(v)||0)+1);
  const groups=[...counts],colors=['#3459da','#38b8a3','#d3dbea'];
  const color=i=>colors[i]||'hsl('+i*137.5%360+' 58% 53%)';
  let end=0;
  el('#donut').style.background='conic-gradient('+groups.map(([,c],i)=>color(i)+' '+end+'% '+(end+=100*c/n)+'%').join(',')+')';
  el('#donut').innerHTML='<div>전체 사원<strong>'+n+'<small>명</small></strong></div>';
  el('ul').innerHTML=groups.map(([v,c],i)=>'<li><span><i style="background:'+color(i)+'"></i>'+fmt(v)+'원</span><b>'+c+'명<small>'+(100*c/n).toFixed(1)+'%</small></b></li>').join('');
  const [max,count]=groups[0];
  el('#note').innerHTML='최고 지급예정액 <b>'+fmt(max)+'원</b><br>'+(count>1?'공동 1위 <b>'+count+'명</b>':'1위 ');
  if(count===1)el('#note').append(data[0][0]);
  const btn=el('#expand');
  function render(all){
    btn.hidden=n<=10;
    btn.textContent=all?'상위 10명만 보기':'상세보기';
    btn.setAttribute('aria-expanded',String(all));
    el('#status').textContent='전체 '+n+'명'+(!all&&n>10?' 중 상위 10명':'')+' · 동률은 사번 오름차순';
    const list=el('#list');
    list.replaceChildren();
    data.slice(0,all?n:10).forEach(([id,v],i)=>{
      const tr=list.insertRow(),cell=tr.insertCell(),amount=tr.insertCell();
      cell.innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span>';
      cell.append(id);
      if(v===max)amount.className='best';
      amount.textContent=fmt(v)+'원';
    });
  }
  btn.onclick=()=>render(btn.getAttribute('aria-expanded')!=='true');
  render(false);
}
const raw=el('#raw'), file=el('#file');
function message(text,error=false){
  el('#message').className=error?'error':'';
  el('#message').textContent=text;
}
function closeManual(){raw.value='';el('#manual').hidden=true}
function applyText(text,source='붙여넣은 표'){
  try{
    const {data,period}=parse(text);
    displayData(data,period,source);
    closeManual();
    message(source+' · '+data.length+'명 반영 완료. 새로고침하면 예시로 돌아갑니다.');
  }catch(e){message(e.message,true)}
}
el('#upload').onclick=()=>file.click();
file.onchange=async()=>{
  const f=file.files[0];
  if(!f)return;
  file.value='';
  try{
    const bytes=await f.arrayBuffer();
    let text;
    try{text=new TextDecoder('utf-8',{fatal:true}).decode(bytes)}
    catch{text=new TextDecoder('euc-kr',{fatal:true}).decode(bytes)}
    applyText(text,f.name);
  }catch{message('CSV 파일을 읽을 수 없습니다. UTF-8로 저장해 주세요.',true)}
};
document.addEventListener('paste',e=>{
  if(e.target===raw)return;
  e.preventDefault();
  applyText(e.clipboardData.getData('text/plain'));
});
el('#paste').onclick=async()=>{
  try{applyText(await navigator.clipboard.readText())}
  catch{message('클립보드에 접근할 수 없습니다. 아래 입력란을 이용하세요.');el('#manual').hidden=false;raw.focus()}
};
el('#apply').onclick=()=>applyText(raw.value);
el('#cancel').onclick=()=>{closeManual();message('')};
displayData(sample,'2026년 11월','HR_수당점검_2026-11.csv');
