"""CPU-only E5 sample index. No network downloads or model API calls."""
import argparse,hashlib,json,os,sys,csv
from pathlib import Path
from build import read,ROOT
from engine import active
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

INDEX=ROOT/'vectors.json'
RAW=ROOT/'01_가상검사소견.csv'
MODEL='Xenova/multilingual-e5-small@761b726dd34fb83930e26aab4e9ac3899aa1fa78'
HASH={'model_quantized.onnx':'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193',
      'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'}
PROMPTS=['배관이 꺾이는 부분에서 벽 두께가 얇아짐','단열재 안쪽으로 빗물이 스며든 흔적','표면에 작은 구멍처럼 파인 자국','도장이 들뜨고 벗겨짐','계기 분기관이 떨리는 현상','주입 후 국소 감육','노즐 외측이 부식됨','소켓 용접부 크랙 의심','플랜지에서 유체가 새는 것으로 의심','보온재가 젖음','안쪽에 찌꺼기가 쌓여 있음','누설 흔적 없음','전회 기록 인용 후 접근 불가','주입점 하류 C01 국부 감육','바닥판 A01 표면 피팅']
def checksum():return hashlib.sha256(RAW.read_bytes()).hexdigest()
class Encoder:
    def __init__(self,root):
        import numpy as np, onnxruntime as ort
        from tokenizers import Tokenizer
        self.np=np
        for name,expected in HASH.items():
            if hashlib.sha256((root/name).read_bytes()).hexdigest()!=expected:raise ValueError('승인된 파일 해시와 다름 '+name)
        self.tk=Tokenizer.from_file(str(root/'tokenizer.json'))
        self.tk.enable_truncation(512)
        self.tk.enable_padding(pad_id=1,pad_token='<pad>')
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=3
        self.net=ort.InferenceSession(str(root/'model_quantized.onnx'),opt,providers=['CPUExecutionProvider'])
    def encode(self,texts):
        np=self.np
        result=[]
        for i in range(0,len(texts),12):
            batch=self.tk.encode_batch(texts[i:i+12])
            inputs={k:np.array([getattr(b,a) for b in batch],dtype=np.int64) for k,a in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
            h=self.net.run(None,inputs)[0]
            mask=inputs['attention_mask'][:,:,None]
            avg=(h*mask).sum(axis=1)/mask.sum(axis=1)
            vectors=avg/np.maximum(np.linalg.norm(avg,axis=1,keepdims=True),1e-10)
            result.extend(np.rint(vectors*100000).astype(int).tolist())
        return result
def records():
    out=[]
    for r in read():
        for now in [True,False]:
            key='금회' if now else '전회'
            if not r[key+'ID']:continue
            raw=r[key+'소견']
            body=active(raw) if now else raw
            loc=r['부위'] if now or r['동일위치']=='동일' else '인접점'
            item=dict(id=r[key+'ID'],tag=r['TAG'],period=key,day=r['검사일'] if now else r['전회일'],plant=r['공장'],kind=r['유형'],loc=loc,raw=raw,body=body,photo=r['사진참조'] if now else '',state=r['상태'] if now else '과거 기록',review=r['검토상태'] if now else '전회 원문',idea=r['검토가설'] if now else "",check=r['기술검토'],need=r['필요자료'],code=r['검토코드'],same=r['동일위치'])
            out.append(item)
    return out
def build_index(encoder):
    rows=records()
    content=[r['kind']+' '+r['loc']+' '+r['body'] for r in rows]
    vectors=encoder.encode(['passage: '+t for t in content])
    query=encoder.encode(['query: '+t for t in PROMPTS])
    assert len(vectors)==len(rows) and all(len(v)==384 for v in vectors+query)
    table=dict(checksum=checksum(),model=MODEL,docs={r['id']:v for r,v in zip(rows,vectors)},questions=dict(zip(PROMPTS,query)))
    INDEX.write_text(json.dumps(table,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def page():
    idx=json.loads(INDEX.read_text(encoding='utf8'))
    if idx['checksum']!=checksum() or idx['model']!=MODEL:raise ValueError('원본 또는 모델 변경. semantic.py --index 로 재색인 필요')
    rows=records()
    idx['rows']=rows
    assert len(idx['docs'])==len(rows) and all(r['id'] in idx['docs'] for r in rows)
    data=json.dumps(idx,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(ROOT/'search_view.html').read_text(encoding='utf-8-sig').replace('/*INDEX*/',data)
    (ROOT/'유사사례.html').write_text(html,encoding='utf8')
    print('indexed',len(rows),'queries',len(idx['questions']))
def serve(enc):
    address='127.0.0.1:8765'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def respond(self,data,mime):
            self.send_response(200)
            self.send_header('Content-Type',mime+'; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if self.headers.get('Host')!=address:return self.send_error(403)
            if urlsplit(self.path).path!='/':return self.send_error(404)
            data=(ROOT/'유사사례.html').read_text(encoding='utf8').replace('data-local="no"','data-local="yes"')
            self.respond(data.encode(),'text/html')
        def do_POST(self):
            if self.path!='/embed' or self.headers.get('Host')!=address or self.headers.get('Origin')!='http://'+address:return self.send_error(403)
            try:
                n=int(self.headers['Content-Length'])
                if n<1 or n>4096:raise ValueError()
                text=json.loads(self.rfile.read(n))
                if not isinstance(text,str) or not 1<=len(text)<=300:raise ValueError()
            except (TypeError,ValueError):return self.send_error(400)
            self.respond(json.dumps(enc.encode(['query: '+text])[0]).encode(),'application/json')
    print('http://'+address+'/  Ctrl+C 종료',flush=True)
    with HTTPServer(('127.0.0.1',8765),Handler) as srv:srv.serve_forever()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--index',action='store_true')
    parser.add_argument('--serve',action='store_true')
    parser.add_argument('--model-dir',type=Path,default=Path(os.getenv('E5_PATH','e5')))
    args=parser.parse_args()
    if args.index or args.serve:enc=Encoder(args.model_dir)
    if args.index:build_index(enc)
    page()
    if args.serve:serve(enc)

