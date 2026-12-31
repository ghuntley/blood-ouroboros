from pathlib import Path
import json
def mooncake(s):
 assert s.endswith('\n')
 return 'print "'+json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\x22')+'";\n'
def meulang(s):
 assert '"' not in s and s.endswith('\n')
 return 'print("'+s[:-1]+'");\n'
wrap={'mooncakesp':mooncake,'meulang':meulang}
rows=[('mooncakesp','Mooncake (Srijan Paul)','mooncake',('def x = 6; print x*7;', '42\n'),('fn sq(x): return x*x; end print sq(9);','81\n'),'print "broken;'),('meulang','meulang','meulang',('var x = 6; print(x*7);','42\n'),('const y = 7; print(y+2);','9\n'),'const x;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminemp/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminemp-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
def moonlua(s):
 from teamluaa import erde as old
 return old(s).replace('"',chr(92)+'034')
