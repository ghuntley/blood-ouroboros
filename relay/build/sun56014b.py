import json,string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Code(str):pass
def unit(c):
 assert ord(c)>31
 return '\v'*(ord(c)-31)+'\f'
def dyn(d,k):
 return d.translate({ord(c):unit(c) for c in set(d)})
def vt(s):
 assert s.lang=='loadstr'
 raw=s.data
 js='(function(s){var out=["set_length 1 0\\n"],buf=[],t=[];for(var i=0;i<256;i++)t[i]="load "+i+" 0\\nprint 1 0\\n";for(i=0;i<s.length;i++){buf.push(t[s.charCodeAt(i)]);if(buf.length==8192){out.push(buf.join(""));buf=[]}}return out.join("")+buf.join("")})('+json.dumps(raw)+')'
 p=Code(D.join(dyn(t,'vtff14') for t in js.split(D))[:-1]+'\n')
 p.js=js
 return p
def host(p):
 alph=''.join(c for c in string.ascii_letters if c not in A+'VF')
 freq=collections.Counter(p.js.replace(D,'')+A)
 single=alph[:-5]
 keys=list(single)+[prefix+c for prefix in alph[-5:] for c in single]
 mp=dict(zip((c for c,n in freq.most_common()),keys))
 assert len(mp)==len(freq)
 t=D.join(x.translate(str.maketrans(mp)) for x in p.js.split(D))
 # Delay expanding the table tokens to avoid repeated copies of long runs.
 rules=[(c,mp[c]) for c in A]+[(mp[c],unit(c).replace('\v','V').replace('\f','F')) for c in sorted(mp,key=lambda c:(-len(mp[c]),c in A))]
 old=','.join(a for a,b in rules);new=','.join(b for a,b in rules)
 return f""".ksm
push {old}
split ,
save key
push {new}
split ,
save val
push {t}
loop {len(rules)}
save msg
idx key _i
idx val _i
get msg
replace
endloop
substr 0 -1
save msg
push V
push 11
char
get msg
replace
save msg
push F
push 12
char
get msg
replace
print
"""
def encoded(s):return dyn(s,'vtff14')[:-1]
wrap={'vtff14':vt}
prior={'ksmc':host}
names={'vtff14':'VTFF'}
ids={'vtff14':123228}
labels={'vtff14':['VTFF','Independent VTFF interpreter / QuickJS WASI']}
bad={'vtff14':encoded('(')}
controls={'vtff14':[(encoded('6*7'),'42'),(encoded('"abc".toUpperCase()'),'ABC'),(encoded('[1,4,9].map(Math.sqrt).join("")'),'123'),('','Hello, World!'),('\f','0'),('comment','0')]}
def register(reg):
 reg('vtff14','qjs',['--std','--script','/tools/sun56014b/vtff14.js'],controls['vtff14'],'esolangs.org/wiki/VTFF?oldid=123228')
