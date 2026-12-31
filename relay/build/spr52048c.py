import json
D='__INSERT_TABLE__'
def emit(s):
 lines=s.splitlines()
 x="v := '"+D+"'. "
 for a,b in zip('0123456789abcdefX','GHIJKLMNPQRSTUVWX'):
  x+="v := v stringByReplacingOccurrencesOfString:'"+a+"' withString:'"+b+"'. "
 for a,b in zip('0123456789abcdefX','GHIJKLMNPQRSTUVWX'):
  x+="v := v stringByReplacingOccurrencesOfString:'"+b+"' withString:'"+spell(a)+"'. "
 assert lines[0].count(D)==1
 a,b=lines[0].split(D)
 x+="stdout println: (('"+a+"' stringByAppendingString:v) stringByAppendingString:'"+b+"'). "
 for z in lines[1:]:
  replace=[]
  for c in '0123456789,':
   if z.count(spell(c))>8:
    z=z.replace(spell(c),c)
    replace.append(c)
  x+="v := '"+z+"'. "
  for c in replace:x+="v := v stringByReplacingOccurrencesOfString:'"+c+"' withString:'"+spell(c)+"'. "
  x+="stdout println:v. "
 return x+'\n'
def spell(c):return 'ach'+bin(ord(c))[2:].translate(str.maketrans('01','oO'))+' '
def table(data,name):
 if name=='achoo48':return data.translate({ord(c):spell(c) for c in '0123456789abcdefX'})
 z=data+'",'+str(len(data))
 if name=='tal48':return z
 return z.translate({c:'00 %02x\n'%c for c in range(128)})
wrap={'objs48':emit}
labels={'objs48':['Objective-S','Scalar message dispatch and output streams subset / qjs']}
def register(reg):
 reg('objs48','qjs',['--std', '--script', '/tools/spr52048c.js'],controls,'objective.st/Language')
controls=[('a := 3 * 7. stdout println: a + 4.', '25\n'), ("stdout println: 'aabb' stringByReplacingOccurrencesOfString:'a' withString:'x'.", 'xxbb\n'), ("stdout print: 'foo' stringByAppendingString:'bar'.", 'foobar')]
negative='stdout print: unknown.'
