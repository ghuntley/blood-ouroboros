import json,string,collections
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Stage(str):pass
def emit(c):
 return ' ...; from . import X%03X as MFFFB\n'%ord(c)
def dyn(d,k):
 return d.translate({ord(c):emit(c) for c in set(d)})
def guest(s):
 assert s.isascii()
 t=Stage('#! ILVM\n'+D.join(dyn(v,'ilvm04') for v in s.split(D)));t.text=s;return t
def pack(s,emit):
 hist=collections.Counter(s.replace(D,''))
 tags={c:c for c in abc}
 used=''.join(emit(c) for c in set(s+abc))
 free=[c for c in string.ascii_letters+'~+=!|;' if c not in used+abc+'ZQ']
 pool=iter(free+[p+c for p in '_@%' for c in free])
 for c,_ in hist.most_common():
  if c not in tags:tags[c]=next(pool)
 body=D.join(v.translate(str.maketrans(tags)) for v in s.split(D))
 pairs=[]
 for c in abc:
  if c in used:tags[c]=next(pool);pairs.append((c,tags[c]))
 pairs+=[(tags[c],emit(c)) for c in sorted(tags,key=lambda c:(-len(tags[c]),hist[c]*len(emit(c))))]
 return body,pairs
def snil(t):
 s=t.text
 body,ops=pack(s,emit)
 q=json.dumps
 assert s.endswith('\n')
 # Only static newline tokens are encoded here. Resolve the last token separately.
 a,b=next((a,b) for a,b in ops if b==emit('\n'))
 assert body.endswith(a)
 x=q(':'+body[:-len(a)]+',')
 for a,b in ops+[(':','#! ILVM\n'),(',',emit('\n')[:-1])]:
  x='badilisha('+x+','+q(a)+','+q(b)+')'
 return 'leta maandishi onyesha '+x+'\n'
wrap={'ilvm04':guest}
hosts={'snil':snil}
labels={'ilvm04':['Important lesbian virtual machine','16-bit counters, transformations, flags, indirect addressing and memory-mapped output / CPython WASI']}
def test(*lines):return '#!\n'+''.join(' ...; from .'+a+' import '+b+' as '+c+'\n' for a,b,c in lines)
tests={'ilvm04':[(test(('', 'X020','C0'),('C0.C0','SUMM','MFFFB')),'@'),(test(('', 'X007','C1'),('C1.C1','TMES','MFFFB')),'1'),(test(('', 'X042','I3'),('M0000','PREV','MFFFB')),'A'),(test(('', 'X001','C0'),('C0','PREV','C0'),('','LGTS','MFFFB')),'\x02')]}
bad={'ilvm04':'#!\n ...; from . import BAD as C2\n'}
def register(reg):reg('ilvm04','python',['-B','/tools/sky58004b.py','ilvm04'],tests['ilvm04'],'esolangs.org/w/index.php?oldid=166218')
def phantom(s):
 import teamjsdp
 # Split escaped line separators across string literals. The two
 # backslashes encode one slash in Phantom while OSIC sees no LF escape.
 return teamjsdp.phantom(s).replace(chr(92)*2+'n',chr(92)*2+'"+"n')
hosts['phantom']=phantom
def lemonscript(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 return "print('"+s[:-1]+"')\n"
hosts['lemonscript']=lemonscript
