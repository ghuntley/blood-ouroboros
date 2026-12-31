from pathlib import Path
import json
def flcc(s):
 assert s.endswith('\n')
 q="'" if "'" not in s else '"'
 assert q not in s
 return 'print('+q+s[:-1]+q+')\n'
wrap={'flcc':flcc}
rows=[('flcc','C.C.','flcc',('let x = 6\nprint(x * 7);\n','42\n'),('const y = "hey"\nprint(y);\n','hey\n'),'@@@\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminem/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminem-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
def yaoyan(s):
 assert s.endswith('\n') and '」' not in s
 return '定 引 为 以 三十四 问 取字 。定 单 为 以 三十九 问 取字 。言 「'+s[:-1].replace('"','」 加 引 加 「').replace("'","」 加 单 加 「")+'」 。\n'
