# SPDX-License-Identifier: 0BSD
import arc49761a as old,string,re
D=old.D
class Text(str):pass
names=dict(zip(old.ABC,string.ascii_uppercase))
def dynamic(d):return d.translate(str.maketrans({c:n+'()' for c,n in names.items()}))
def emit(s):
 values={n:old.dyn(c,'tham') for c,n in names.items()}
 keys=dict(zip(sorted(set(re.findall(r'[0-9]+B\^O',s))),string.ascii_lowercase))
 values.update({v:k for k,v in keys.items()})
 def enc(s):return ''.join(']('+str(ord(c))+')' for c in s)
 defs=''.join(':0'+n+enc(v)+':' for n,v in values.items())
 def cook(s):return ''.join(keys[k]+'()' if k in keys else enc(k) for k in re.findall(r'[0-9]+B\^O|.',s))
 t=Text(defs+D.join(map(cook,s.split(D))))
 t.prefix=defs;t.keys=keys;t.raw=s
 return t
def bridge(t):
 def out(s):return ''.join("'"+x+'!' for x in s)
 functions={old.mapping(c):dynamic(c) for c in old.ABC}
 tags=dict(zip(t.keys,'rstuvwxyz0123456789ABCDEF+():;'))
 functions.update({v:t.keys[k]+'()' for k,v in tags.items()})
 def code(s):return ''.join(tags.get(k,out(''.join(']('+str(ord(x))+')' for x in k))) for k in re.findall(r'[0-9]+B\^O|.',s))
 return "'G[]"+''.join("'"+k+'['+out(v)+']' for k,v in functions.items())+out(t.prefix)+D.join(map(code,t.raw.split(D)))
wrap={'integ55':emit}
negative='](+(1))'
labels={'integ55':['Integ','Integer tape, nested prefix arithmetic and user operators / CPython WASI']}
def register(reg):reg('integ55','python',['-B','/tools/spr52055c/main.py'],[('](+(60)(5))','A'),('}(3)(66)]({(3))','B'),(':1a]({(1)):a(2)(97)','a'),(':0b](88):b()b()','XX')],'esolangs.org/wiki/Integ')
