// All recomputation starts from the immutable v0.3 records.
const originalW=[40,30,15,15],originalC=[80,60,40,20],baseIndex=new Map(baseline.map(r=>[r.TAG,r]));
let weights=originalW.slice(),cuts=originalC.slice();
const isPriority=r=>r.상태==='우선 검토',isUrgent=r=>r.상태==='현장 확인';
const band=n=>levels[cuts.filter(c=>n<c).length];
const notation=r=>unrated(r)?'—':exact(r)?r.확정점수+' '+r.등급:r.하한+'~'+r.상한;
const sum=a=>a.reduce((x,y)=>x+y,0);
function trial(r){
 const d={...r,기준점수:notation(r),기준등급:r.등급,기준상태:r.상태,우선변동:'유지',가중치_SPLR:weights.join('/'),등급하한_ABCD:cuts.join('/'),계산판:'0.4'};
 if(unrated(r))return d;
 // Common denominator of 40,30,15,15 is 120. Round the total once to 0.1.
 let low=0,high=0;
 basis.forEach((key,i)=>{
  const v=r[key],scale=weights[i]*(120/originalW[i]);
  const bound=i===1?caps[r.현상]:originalW[i];
  if(v!=='?')low+=v*scale;
  high+=(v==='?'?bound:v)*scale;
  d[key]=v==='?'?'?':Math.round(v*scale/12)/10;
 });
 const a=d.하한=Math.round(low/12)/10,b=d.상한=Math.round(high/12)/10;
 d.확정점수=exact(r)?a:'';
 d.등급=exact(r)?band(a):band(a)===band(b)?band(a)+' 범위':band(a)+'~'+band(b);
 d.상태=a>=cuts[1]?'우선 검토':exact(r)?'일반 검토':'자료 보완';
 d.잠재우선=a<cuts[1]&&b>=cuts[1]?'예':'아니오';
 d.우선변동=isPriority(d)===isPriority(r)?'유지':isPriority(d)?'신규 우선':'우선 이탈';
 d.등급변경=r.기존상태==='우선 검토'&&!isPriority(d)?'기존 우선 재검토':r.기존상태!=='우선 검토'&&isPriority(d)?'신규 우선':'유지';
 const notes=r.확인사항.split(' / ').filter(s=>!s.includes('60점 경계')&&!s.startsWith('기존 우선 건'));
 if(d.잠재우선==='예')notes.push(cuts[1]+'점 경계 확인');
 if(d.우선변동==='우선 이탈'||d.등급변경==='기존 우선 재검토')notes.push('기존 검토 건 자동 해제 금지');
 d.확인사항=notes.join(' / ');
 return d;
}
function currentReport(r){
 const fragment=document.createElement('template');fragment.innerHTML=r.report;
 const page=fragment.content;
 page.querySelector('.summary').textContent=r.상태+' / '+notation(r)+'　'+r.확인사항;
 const head=page.querySelectorAll('h3')[1],box=head.nextElementSibling;
 head.textContent='02　시뮬레이션 v0.4　/　기준안 '+r.기준점수+' → 현재 '+notation(r)+'　'+r.우선변동;
 const cells=box.querySelectorAll('dd');
 basis.forEach((k,i)=>{cells[i].textContent=(r[k]===''?'—':r[k])+' / '+weights[i]+'　'+r[['현재판단','진행판단','위치판단','반복판단'][i]]});
 cells[5].textContent=r.기존4점+'　'+r.기존상태+'　/　'+r.등급변경;
 const note=document.createElement('small');note.textContent='A·B·C·D 하한 '+cuts.join(' / ')+'　·　합계는 반올림 전 기여도로 계산';
 box.after(note);show(fragment.innerHTML,r.TAG+' 시뮬레이션 검토서');
}
function valid(w,c){
 return [w,c].every(a=>Array.isArray(a)&&a.length===4&&a.every(n=>Number.isInteger(n)&&n>=0&&n<=100))&&sum(w)===100&&c.every((n,i)=>n>0&&(!i||n<c[i-1]))
}
function sync(){
 $('mode').textContent=weights.join()==originalW.join()&&cuts.join()==originalC.join()?'기준안':'조정안';
 $('sum').textContent='합계 '+sum(weights)+'%';
 $('cutDescription').textContent='B 하한 '+cuts[1]+'점 이상 우선 검토 · E는 '+cuts[3]+'점 미만';
 for(let i=0;i<4;i++){
  $('w'+i).value=weights[i];$('wv'+i).textContent=weights[i]+'%';
  const range=$('c'+i),num=$('cv'+i);
  num.min=range.min=(cuts[i+1]??0)+1;num.max=range.max=(cuts[i-1]??101)-1;
  range.value=num.value=cuts[i];bounds[i]=cuts[i]+(i?'~＜'+cuts[i-1]:'~100');
 }
 bounds[4]=cuts[3]+' 미만';
 data=baseline.map(trial);
}
function setPlan(w,c){
 if(!valid(w,c))throw Error('가중치 합계는 100, 등급 시작점은 A > B > C > D > 0이어야 합니다.');
 weights=w.slice();cuts=c.slice();sync();$('message').textContent='';render()
}
function redistribute(i,n,origin){
 const rest=100-n,indices=[0,1,2,3].filter(k=>k!==i),total=100-origin[i];
 const shares=indices.map(k=>({k,x:rest*(total?origin[k]/total:1/3)}));
 const values=origin.slice();values[i]=n;
 for(const {x,k} of shares)values[k]=Math.floor(x);
 shares.sort((a,b)=>(b.x%1)-(a.x%1));
 for(let j=0;sum(values)<100;j++)values[shares[j].k]++;
 return values
}
basis.forEach((k,i)=>{
 const label=['현재 소견','진행','위치','반복'][i];
 $('weights').insertAdjacentHTML('beforeend','<label class="slider"><span><i class="z'+k+'"></i>'+label+'</span><input id="w'+i+'" aria-label="'+label+' 가중치" type="range" min="0" max="100"><strong id="wv'+i+'"></strong></label>');
 $('cuts').insertAdjacentHTML('beforeend','<div class="slider"><span>'+levels[i]+' '+['최우선','우선','집중','일반'][i]+'</span><input id="c'+i+'" aria-label="'+levels[i]+' 하한" type="range"><input type="number" aria-label="'+levels[i]+' 시작 점수" id="cv'+i+'"></div>');
 let origin;
 $('w'+i).onpointerdown=()=>origin=weights.slice();
 $('w'+i).oninput=e=>setPlan(redistribute(i,+e.target.value,origin||weights),cuts);
 $('w'+i).onchange=()=>origin=null;
 function cut(e){const c=cuts.slice(),t=e.target;c[i]=Number(t.value);
 if(valid(weights,c))setPlan(weights,c);else{t.value=cuts[i];$('message').textContent='허용 범위 '+t.min+'~'+t.max+'점의 정수를 입력하세요.'}}
 $('c'+i).oninput=cut;$('cv'+i).onchange=cut
});
$('manual').onclick=()=>{
 show('<div id="manualBody"><h2>가중치 직접 입력</h2><p>네 항목의 합계를 100%로 맞추세요.</p>'+basis.map((k,i)=>'<label>'+names[i]+' <input id="entry'+i+'" type="number" min="0" max="100" value="'+weights[i]+'"> %</label>').join('')+'<p id="entrySum"></p><button class="major" id="applyEntry">적용</button></div>','가중치');
 const values=()=>basis.map((k,i)=>$('entry'+i).valueAsNumber);
 function check(){const v=values();$('entrySum').textContent='합계 '+(Number.isFinite(sum(v))?sum(v)+'%':'—');$('applyEntry').disabled=!valid(v,cuts)}
 $('manualBody').oninput=check;check();$('applyEntry').onclick=()=>{setPlan(values(),cuts);$('detail').close()}
};
$('preset').onclick=()=>setPlan([30,45,10,15],originalC);
$('defaults').onclick=()=>setPlan(originalW,originalC);
function downloadFile(content,name,type='application/json'){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function readFile(id,callback){
 const el=$(id);el.onchange=async()=>{const f=el.files[0];if(!f)return;
 try{if(f.size>500000)throw Error('파일 크기 초과');const input=JSON.parse(await f.text());callback(input)}
 catch(err){alert('파일을 적용하지 못했습니다. '+err.message)}finally{el.value=''}};el.click()
}
$('saveCfg').onclick=()=>downloadFile(JSON.stringify({version:'0.4',weights,cuts},null,2),'검토안_'+weights.join('-')+'_'+cuts.join('-')+'.json');
$('loadCfg').onclick=()=>readFile('cfgFile',x=>{if(x.version!=='0.4')throw Error('설정 버전 확인');setPlan(x.weights,x.cuts)});
function inspectSubset(label,fn){
 reset('전체');drill(label,fn);$('count').scrollIntoView({block:'center'})
}
function compareAll(){
 $('deltas').replaceChildren();$('outcomes').replaceChildren();
 const priorities=isPriority,edge=r=>r.잠재우선==='예';
 for(const [label,test] of [['A등급',r=>r.등급==='A'],['B등급',r=>r.등급==='B'],['우선 합계',priorities],['경계 미확정',edge]]){
  const before=baseline.filter(test).length,after=data.filter(test).length,delta=after-before;
  const max=Math.max(1,...[baseline,data].flatMap(batch=>[batch.filter(isPriority).length,batch.filter(edge).length]));
  btn('deltas','<span>'+label+'</span><i><u style="width:'+before*100/max+'%"></u><u style="width:'+after*100/max+'%"></u></i><b>'+before+' → '+after+'</b><em>'+(delta>0?'+':'')+delta+'</em>','delta',()=>inspectSubset(label,test),'회색 기준안 / 청록 현재안 · 현재 목록 조회')
 }
 for(const [label,fn] of [['신규 우선',r=>r.우선변동==='신규 우선'],['우선 이탈',r=>r.우선변동==='우선 이탈'],['확정 등급 변경',r=>exact(r)&&r.기준등급!==r.등급],['경계 미확정',edge]]){
  const n=data.filter(fn).length;
  btn('outcomes',label+' <b>'+n+'건</b> ↗','',()=>inspectSubset(label,fn)).disabled=!n
 }
 $('outcomes').insertAdjacentHTML('beforeend','<small>우선 합계에는 하한이 B 이상인 미확정 건도 포함합니다. 기존 검토 건은 자동 해제하지 않습니다.</small>');
 calculateMetrics()
}


// Two independent, score-hidden reads and explicit adjudication.
const marks=[{},{},{}],choices=['','현장 확인','우선','일반','보류'];
const slot=()=>Number($('who').value);
function both(t){return !!(marks[0][t]&&marks[1][t])}
function conflict(t){return both(t)&&marks[0][t]!==marks[1][t]}
function reference(t){return both(t)?(conflict(t)?marks[2][t]||'':marks[0][t]):''}
function mark(t,v){
 const i=slot();if(marks[i][t]===v)return;
 if(i<2)delete marks[2][t];
 if(v)marks[i][t]=v;else delete marks[i][t]
}
function progress(){
 $('progress').textContent='입력 '+Object.keys(marks[slot()]).length+'건 · 표시 '+$('reviewList').children.length+'건'
}
function reviewRows(){
 const i=slot(),panel=$('reviewList'),q=$('reviewSearch').value.trim().toLowerCase();
 $('reviewFilter').options[0].textContent=i===2?'전체 불일치':'전체';
 $('reviewTitle').textContent=i===2?'검사자 간 불일치 합의':'원문 독립 판정 · 점수 숨김';
 $('markHelp').textContent=i===2?'두 판정이 다른 사례를 확인해 최종 판정을 선택하세요. 한 명의 판정이 바뀌면 해당 합의도 초기화됩니다.':'다른 검사자의 결과를 보지 않고 현장 확인, 우선 검토, 일반 검토, 근거 부족으로 인한 보류 중 하나를 선택하세요.';
 $('exportRef').hidden=i!==2;
 panel.replaceChildren();
 for(const r of baseline){
  const t=r.TAG;
  if(![t,r.부위,r.유형].join(' ').toLowerCase().includes(q)||($('reviewFilter').value==='pending'&&marks[i][t])||(i===2&&!conflict(t)))continue;
  const line=document.createElement('div');line.className='case';
  line.innerHTML='<div><b>'+txt(t)+'　'+txt(r.유형)+' · '+txt(r.부위)+'</b><small>'+txt(r.재질가정+' / '+r.서비스가정)+'</small><p>전회 '+txt(r.전회일)+'　'+txt(r.전회소견||'자료 없음')+'</p><p>금회 '+txt(r.검사일)+'　'+txt(r.금회소견)+'</p>'+(i===2?'<b>검사자 1　'+marks[0][t]+'　/　검사자 2　'+marks[1][t]+'</b>':'')+'</div>';
  const s=document.createElement('select');s.setAttribute('aria-label',t+' 판정');
  for(const v of choices)s.add(new Option(v||'미판정',v));s.value=marks[i][t]||'';
  s.onchange=()=>{mark(t,s.value);if($('reviewFilter').value==='pending'&&s.value)line.remove();progress()};
  line.append(s);panel.append(line)
 }
 progress();if(!panel.children.length)panel.textContent='이 조건에 해당하는 사례가 없습니다.'
}
function startReview(who){
 $('who').value=who;$('reviewSearch').value='';$('reviewFilter').value='all';
 reviewRows();$('review').showModal()
}
$('judge').onclick=()=>startReview(0);$('adjudicate').onclick=()=>startReview(2);
$('who').onchange=()=>{$('reviewFilter').value='all';$('reviewSearch').value='';reviewRows()};
$('reviewSearch').oninput=reviewRows;$('reviewFilter').onchange=reviewRows;
$('leave').onclick=()=>$('review').close();
$('review').onclose=()=>{$('performance').open=true;render()};
const pair=t=>[marks[0][t],marks[1][t]].join('/');
$('storeMarks').onclick=()=>{
 const i=slot(),file={dataset,reviewer:i,labels:marks[i]};
 if(i===2)file.pairs=Object.fromEntries(Object.keys(marks[2]).map(t=>[t,pair(t)]));
 downloadFile(JSON.stringify(file,null,2),['검사자1','검사자2','합의'][i]+'_판정.json')
};
$('readMarks').onclick=()=>readFile('markFile',f=>{
 const i=slot();
 if(f.dataset!==dataset||f.reviewer!==i||!f.labels||typeof f.labels!=='object'||Array.isArray(f.labels))throw Error('자료 또는 검사자 번호 불일치');
 const entries=Object.entries(f.labels);
 if(entries.some(([t,v])=>!baseIndex.has(t)||!choices.slice(1).includes(v)||(i===2&&(!conflict(t)||f.pairs?.[t]!==pair(t)))))throw Error('판정값 또는 합의 대상 불일치');
 if(entries.some(([t,v])=>marks[i][t]&&marks[i][t]!==v)&&!confirm('겹치는 TAG의 기존 판정을 바꿀까요? 변경된 독립 판정의 합의는 초기화됩니다.'))return;
 entries.forEach(([t,v])=>mark(t,v));reviewRows()
});
const eligible=r=>['현장 확인','우선','일반'].includes(reference(r.TAG));
const predicted=r=>isUrgent(r)||isPriority(r);
const misses=r=>eligible(r)&&reference(r.TAG)!=='일반'&&!predicted(r);
const falseAlert=r=>reference(r.TAG)==='일반'&&predicted(r);
const urgentMiss=r=>reference(r.TAG)==='현장 확인'&&!isUrgent(r);
const ratio=(n,d)=>d?((n*100/d).toFixed(1)+'% ('+n+'/'+d+')'):'—';
function stats(records){
 const rows=records.filter(eligible),n=rows.length;
 const tp=rows.filter(r=>reference(r.TAG)!=='일반'&&predicted(r)).length;
 const fp=rows.filter(falseAlert).length,fn=rows.filter(misses).length;
 return [n,ratio(tp,tp+fn),ratio(tp,tp+fp),n?fn:'—',n?fp:'—',rows.some(r=>reference(r.TAG)==='현장 확인')?rows.filter(urgentMiss).length:'—']
}
function calculateMetrics(){
 const paired=baseline.filter(r=>both(r.TAG)),agreed=paired.filter(r=>!conflict(r.TAG));
 const n=paired.length;
 const expected=sum(choices.slice(1).map(label=>paired.filter(r=>marks[0][r.TAG]===label).length*paired.filter(r=>marks[1][r.TAG]===label).length));
 const kappa=expected===n*n?'—':((agreed.length*n-expected)/(n*n-expected)).toFixed(2);
 $('nRef').textContent='비교 가능 '+data.filter(eligible).length+' / '+data.length+'건　·　독립 판정 일치율 '+ratio(agreed.length,paired.length)+'　·　κ '+kappa+'　·　미합의 '+paired.filter(r=>!reference(r.TAG)).length+'건';
 $('metrics').innerHTML='<table><thead><tr><th>구분</th><th>대상</th><th>재현율</th><th>정밀도</th><th>선별 누락</th><th>오탐</th><th>현장 확인 누락</th></tr></thead><tbody>'+[baseline,data].map((rows,i)=>'<tr><td>'+(i?'현재안':'기준안')+'</td>'+stats(rows).map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 $('errors').replaceChildren();
 if(!data.some(eligible))$('errors').textContent='두 검사자가 독립 판정하고 불일치를 조정하면 실제 비교값이 표시됩니다.';
 else for(const [label,fn] of [['선별 누락',misses],['오탐',falseAlert],['현장 확인 누락',urgentMiss],['새로 누락',r=>misses(r)&&!misses(baseIndex.get(r.TAG))]]){
 const n=data.filter(fn).length;btn('errors',label+' '+n+'건 ↗','',()=>inspectSubset(label,fn)).disabled=!n}
}
$('exportRef').onclick=()=>csvDownload(data.map(r=>({TAG:r.TAG,검사자1:marks[0][r.TAG]||'',검사자2:marks[1][r.TAG]||'',최종:reference(r.TAG),성능포함:eligible(r)?'예':'아니오',기준상태:r.기준상태,변경상태:r.상태,기준점수:r.기준점수,변경점수:notation(r),누락:misses(r),오탐:falseAlert(r),현장누락:urgentMiss(r),가중치_SPLR:r.가중치_SPLR,하한_ABCD:r.등급하한_ABCD})),'판정비교.csv');
function csvDownload(list,file){
 const keys=Object.keys(list[0]||data[0]).filter(x=>x!=='report');
 const row=arr=>arr.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',');
 const csv=[row(keys),...list.map(r=>row(keys.map(k=>r[k])))].join('\r\n');
 downloadFile('\ufeff'+csv,file,'text/csv;charset=utf-8')
}

