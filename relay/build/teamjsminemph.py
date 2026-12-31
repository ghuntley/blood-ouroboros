from pathlib import Path
import json
def pastel(s):
 assert s.endswith('\n') and all(c not in s[:-1] for c in '\n\r\t\\')
 q='"' if '"' not in s else "'"
 assert q not in s
 return '(print '+q+s[:-1]+q+')\n'
wrap={'pastel':pastel}
rows=[('pastel','Pastel','pastel',('(print (* 6 7))','42\n'),('(define x 6) (print (+ x 3))','9\n'),'(print (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminemph/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminemph-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
