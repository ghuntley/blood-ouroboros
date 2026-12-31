D='__INSERT_TABLE__'
# Shortest constant expression search within a bounded working range.
best={0:'~',8:"'",64:"''"}
for _ in range(13):
 for n,s in best.copy().items():
  for op,m in [('+',n+1),('-',n-1),('++',n+8),('--',n-8),('*',n*2),('**',n*8),('/',n//2),('//',n//8),('^',n*n)]:
   t=s+(' ' if s[-1]==op[0] else '')+op
   if 0<=m<256 and (m not in best or len(t)<len(best[m])):best[m]=t
lut={i:best[i]+'!' for i in range(128)}
def table(d):return d.translate(lut)
class Program(str):pass
def encode(s):
 p=Program(D.join(table(x) for x in s.split(D)));p.raw=s
 return p
def under(p):
 keys='0123456789abcdefX'
 def writes(s):return ''.join("'"+x+'.' for x in s)
 pre='v'+''.join('['+writes(table(c))+"]v*'"+c+'<' for c in keys)+'^'
 return pre+D.join(writes(table(x)) for x in p.raw.split(D))+"'\n"
replace={'mascarpone':under}
controls=[("'**+!",'A'),('++:+:%+!!','17'),('++<!!->','87654321'),(encode('OK'),'OK')]
bad=';'
# registered
wrap={'dork23':encode}
labels={'dork23':['Dorklang','Dorklang unsigned arithmetic, loops, stack switching, stack addition and output subset / CPython WASI']}
def register(reg):reg('dork23',"python",["-B","/tools/arc53823b.py"],controls,'github.com/theTardigrade/dorklang/blob/b5298ca848f7ba110263ece302406c36da160bd7/README.md')
