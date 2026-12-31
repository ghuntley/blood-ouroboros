from goteaml import line
def witcherscript(s):
 t=line(s)
 assert not any(c in t for c in '\r\n\t')
 return "medallion('"+t.replace(chr(92),chr(92)*2).replace("'",r"\'")+"')\n"
def yalul(s):
 t=line(s)
 assert '"' not in t
 return 'print("'+t+'")\n'
def yp_single(s):
 t=line(s)
 assert t.isascii() and '\\(' not in t and '\n' not in t
 ops=''
 for ch in ('\\',' ', '"',"'","{","}",'[',']','$',';','#'):
  if ch not in t or (ch not in '\\\"\'' and t.count(ch)<12):continue
  marker=next((x for x in '~^!@|?+,:*<>/' if x not in t),None)
  if marker is None:
   marker='~Z'
   while marker in t:marker+='Z'
  t=t.replace(ch,marker)
  q=r'\x%02x'%ord(ch) if ch in '\\\"\'' else ch
  ops+=".replace('"+marker+"','"+q+"')"
 return "print('"+t+"'"+ops+")\n"
wrap={'witcherscript':witcherscript,'yalul':yalul}
labels={'witcherscript':['WitcherScript','rwnicholas/WitcherScript'],'yalul':['Yalul','ovaladares/yalul']}
def register(reg):
 reg('witcherscript','python',['-B','/tools/pymuz27/start.py'],[('contract gold = 6\nmedallion(gold * 7)\n','42.0\n'),('medallion(witcher_speed("hi", 2))\n','hihi\n'),(witcherscript("X'Y\\Z\n"),"X'Y\\Z\n")],'github.com/rwnicholas/WitcherScript')
 reg('yalul','python',['-B','/tools/pymuz27/ya.py'],[('def amount = 6\nprint(amount * 7)\n','42\n'),('print("abc")\nprint("def")\n','abc\ndef\n'),(yalul("x'y\n"),"x'y\n")],'github.com/ovaladares/yalul')
