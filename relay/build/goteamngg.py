from goteaml import line
from json import dumps
def silver(s):
 t=line(s)
 pairs=[]
 for k in (65536,16384,4096,1024,256,64,16,4,1):
  key='~S'+str(k)+'~'
  run=chr(92)*k
  if key in t or t.count(run)*k<100:continue
  pairs.append((key,k))
  t=t.replace(run,key)
 check=t
 for key,k in pairs:check=check.replace(key,chr(92)*k)
 if check!=line(s):pairs=[];t=line(s)
 expr=dumps(t,ensure_ascii=False)
 for key,k in pairs:
  expr='import("core:string").replace('+expr+','+dumps(key)+',import("core:string").repeat('+dumps(chr(92))+','+str(k)+'))'
 return 'import("core:io").println('+expr+')\n'
wrap={'silver':silver}
labels={'silver':['Silver','nate-maxwell/silver-lang']}
def register(reg):
 reg('silver','goteamnggsilver',[],[('let x = 6\nimport("core:io").println(x*7)\n','42\n'),(silver('a\nb\n'),'a\nb\n')],'github.com/nate-maxwell/silver-lang')
