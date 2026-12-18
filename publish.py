from pathlib import Path
import subprocess,sys
base=Path(__file__).resolve().parent
source=base/'src'
subprocess.run([sys.executable,'build.py'],cwd=source,check=True)
subprocess.run([sys.executable,'-m','unittest'],cwd=source,check=True)
for infile,name in [('대시보드.html','index.html'),('유사사례.html','search.html'),('독립판정_1.html','review1.html'),('독립판정_2.html','review2.html')]:
    s=(source/infile).read_text(encoding='utf-8-sig').replace('대시보드.html','index.html').replace('유사사례.html','search.html')
    if name=='index.html':s=s.replace('시뮬레이션　','가상 자료 · 시뮬레이션　')
    if name=='search.html':s=s.replace('파일 모드 ·','정적 배포 ·')
    (base/name).write_text(s,encoding='utf-8')
