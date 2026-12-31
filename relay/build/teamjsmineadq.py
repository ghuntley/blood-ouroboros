import json
from pathlib import Path
import pymmp45
def ndklang(s):return pymmp45.ndklang(s).removesuffix('\n')
def canvas(s):
 assert s and s.isascii() and s.isprintable(),repr(s[:90])
 return s+'Ｔ'
wrap={'canvas':canvas,'ndklang':ndklang}
rows=[('canvas','Canvas','canvas',('６７＋','13'),('３５×Ｔ','15'),'＋')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
