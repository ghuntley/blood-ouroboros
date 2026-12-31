from goteaml import line
from json import dumps
def ukrcode(s):return 'написати('+dumps(line(s),ensure_ascii=False)+')\n'
def zhongyu(s):return '打印('+dumps(line(s),ensure_ascii=False)+')\n'
def velice_ascii(s):
 from pymuz30 import velice
 return ''.join(ch if ch.isascii() else '\\u{'+format(ord(ch),'x')+'}' for ch in velice(s))
wrap={'ukrcode':ukrcode,'zhongyu':zhongyu}
labels={'ukrcode':['UkrCode','UkrCodeOfficial/UkrCode'],'zhongyu':['ZhongYu','xic73091-tech/zhongyu']}
def register(reg):
 reg('ukrcode','python',['-B','/tools/pymuz33/uk.py'],[('сума = 6\nнаписати(сума * 7)\n','42\n'),('написати("Привіт")\n','Привіт\n'),(ukrcode('x"y\\z\n'),'x"y\\z\n')],'github.com/UkrCodeOfficial/UkrCode')
 reg('zhongyu','python',['-B','/tools/pymuz33/zh.py'],[('定义 数 = 6\n打印(数 * 7)\n','42\n'),('打印("你好")\n','你好\n'),(zhongyu('x"y\\z\n'),'x"y\\z\n')],'github.com/xic73091-tech/zhongyu')
def velice_compact(s):
 t=line(s)
 a,b=[c for c in "GHIJKLMNOPQRSTUVWYZ~%|?^@!" if c not in t][:2]
 q=t.replace(chr(92),a).replace('"',b).replace("'",r"\x27")
 q=''.join(ch if ch.isascii() else '\\u{'+format(ord(ch),'x')+'}' for ch in q)
 return "print(replace(replace('"+q+"',chr("+str(ord(a))+"),chr(92)),chr("+str(ord(b))+"),chr(34)))\n"
def ypsh_compact(s):
 t=line(s)
 assert t.isascii() and '\\(' not in t and '\n' not in t
 ops=''
 for ch in ('\\',' ', '"',"'","{","}",'[',']','$',';','#'):
  if ch not in t or (ch not in '\\\"\'' and t.count(ch)<12):continue
  marker=next(x for x in '~^!@|?+,:*<>/GHIJKLMNOPQRSTUVWYZ' if x not in t)
  t=t.replace(ch,marker)
  q=r'\x%02x'%ord(ch) if ch in '\\\"\'' else ch
  ops+=".replace('"+marker+"','"+q+"')"
 return "print('"+t+"'"+ops+")\n"
