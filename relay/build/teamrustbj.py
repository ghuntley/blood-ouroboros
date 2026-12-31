from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def cortex(s):
 assert chr(34) not in s
 return '"'+s+'"\n'
def heh(s):
 assert s.endswith('\n')
 return 'sys.print('+q(s[:-1]).replace('{',chr(92)+'{')+')\n'
def rivo(s):
 assert s.endswith('\n')
 return 'desabafa('+q(s[:-1])+');\n'
wrap=dict(cortex=cortex,heh=heh,rivo=rivo)
rows=[('rivo','Rivo','GAlmeidaDev/rivo-lang','desabafa(6*7);','desabafa("Hi");','\n'),('heh','Heh','Lord1Egypt/Heh','sys.print(6*7)\n','sys.print("Hi")\n','\n'),('cortex','Cortex','DanielGaull/cortex','6*7','"Hi"','')]
labels={n:[name,name+' Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,url,a,b,end in rows:reg(n,'teamrustbj',[n],[(a,'42'+end),(b,'Hi'+end)],'github.com/'+url)
def thingscript(s):
 assert s.startswith('"') and s.endswith('"\n') and '"' not in s[1:-2]
 return 'out := import("fmt"); out.printf("%c%s%c%c",34,"'+s[1:-2]+'",34,10)\n'
wrap['thingscript']=thingscript
from goteamj import xslt
wrap['xslt']=lambda s:xslt(s).replace(chr(92),'&#92;')
