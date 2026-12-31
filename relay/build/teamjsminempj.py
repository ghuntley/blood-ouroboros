from pathlib import Path
import json
def mosla(s):
 assert s.endswith('\n')
 clean=s.replace('\\\\','').replace('\\"','')
 assert '"' not in clean and '\\' not in clean
 return '"'+s[:-1]+'"\n'
def lpp_single(s):
 from teamluao import lpp
 source=lpp(s)
 assert "'" not in source
 return source.replace('"',"'")
wrap={'mosla':mosla}
rows=[('mosla','MOSLA','mosla',('let x=6; x*7','42\n'),('"Hi"+"!"','Hi!\n'),'let x =')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempj-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
