import ivy50649a as old
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def tab(s):
 assert s.replace(D,'X').isalnum()
 t=old.Encoded('{source:'+s+',answer:[source]}[answer]')
 t.raw=s.raw
 return t
def grr(s):
 t=s.target
 assert not set(t).intersection(' []\nΏλΞΩ')
 a,b=tab(old.sta(D)).split(D)
 codes={'α':old.trans(a),'ω':old.trans(b)}
 codes.update({c:old.trans(old.stac(c)) for c in sorted(set(t+A))})
 return '[Ώ <- Ξα'+t+'ωΩ\n'+'\n'.join('Ξ'+c+' <- '+v+'Ξ' for c,v in codes.items())+'\nΞΩ <- λ]'
def table(d,k):return old.dynamic(d,'staccues')
wrap={'tab56043':tab}
labels={'tab56043':['Table','Rdococ symbol, lexical table, lazy index and update evaluator / CPython WASI']}
refs={'tab56043':'esolangs.org/w/index.php?title=Table&oldid=154566'}
tests={'tab56043':[('{a:yes,b:[a]}[b]','yes'),('({x:foo}&{x:bar})[x]','bar'),('{input:on,f:{on:true,off:false},v:[f][[input]]}[v]','true'),('{id:{output:[input]},v:([id]&{input:ok})[output]}[v]','ok')]}
bad={'tab56043':'{x:[x]}[x]'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sun56043a/table.py',k],tests[k],refs[k])
