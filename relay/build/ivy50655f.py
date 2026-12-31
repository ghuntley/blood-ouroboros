from ivy50655d import names,D,alpha
from ivy50655e import dynamic as rot
def ins(c):
 a,b=divmod(ord(c),8)
 return f'{a:X}8*{b}+#'
tbl={i:ins(chr(i)) for i in range(128)}
def dynamic(d):return rot(d).translate(tbl)
class Program(str):pass
def emit(s):
 p=Program(D.join(t.translate(tbl) for t in s.split(D)));p.text=s;return p
def pack(t):
 import re
 pat=r'q>a>b>s>[a-p]>[a-p]>r>q>a>a>s>a>b>r>t>'
 expr=[];pos=0
 for m in re.finditer('(?:'+pat+'){2,}',t):
  if m.start()!=pos:expr.append("'"+t[pos:m.start()]+"'")
  src=m[0][8::30]
  assert len(src)*30==len(m[0])
  data=''.join(a+b for a,b in zip(src,m[0][10::30]))
  expr.append("(string.gsub('"+data+"','(.)(.)','q>a>b>s>%1>%2>r>q>a>a>s>a>b>r>t>'))")
  pos=m.end()
 if pos<len(t):expr.append("'"+t[pos:]+"'")
 return '..'.join(expr)
def bridge(p):
 a,b=p.text.replace('.','~').split(D)
 assert not any(c in a+b for c in "'\\\n")
 js="local t={"+','.join("['"+k+"']='"+v+">'" for k,v in names.items())+"} "
 return "#"+js+"local r=(string.gsub('"+D+"','.',t)) gen_text((string.gsub("+pack(a)+"..r.."+pack(b)+",'.',function(c) local n=c=='~'and 46 or string.byte(c) return string.format('%X8*%X+#',(n-n%8)/8,n%8) end)))"
wrap={'ns55':emit}
labels={'ns55':['NS!','Hex digits, stack arithmetic, bitwise operations and output / CPython WASI']}
negative='A+#'
def register(reg):
 reg('ns55','python',['-B','/tools/ivy50655f/main.py'],[
 ('67*i','42'),('88*1+$1+#','AB'),('93-2/i','3'),('D4*#','4')],'esolangs.org/wiki/NS%21')
