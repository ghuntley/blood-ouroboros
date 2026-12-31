import json
D='__INSERT_TABLE__'
labels={'movlang03':['MovLang','Byte segments, indexed and indirect moves, macros and unique IDs / C WASI']}
codes={i:'m%02x '%i for i in range(256)}
header=''.join('#macro '+codes[i]+'#unfolds C[#uniq] %02x #end_macro\n'%i for i in codes)
header+='#macro many #unfolds '+'C[#uniq] 2e '*64+'#end_macro\n'
def table(d,k):return d
class Mov(str):
 def replace(self,x,y,*args):
  if x!=D:return super().replace(x,y,*args)
  s=self.raw.replace(D,y).encode().decode('latin1')
  assert '\0' not in s
  return header+s.replace('.'*64,'\0').translate({**codes,0:'many '})
def mov(s):
 assert hasattr(s,'left')
 t=Mov(D);t.raw=s;return t
wrap={'movlang03':mov}
def host(t):
 import pymp18
 start=pymp18.generator(t.raw).split('std.out.puts(')[0]
 prog="std.out.puts('"+header.replace('\n','\\n')+"');let tab=["+','.join("'"+('many ' if not i else codes[i])+"'" for i in range(256))+"];"
 prog+="for(let i=0;i<r.length;i++){let s='.'.repeat(r.length-1-i)+r[i].padEnd(2*i+1,'.')+'.'.repeat(r.length-1-i);"
 prog+="s=unescape(encodeURIComponent(s)).replaceAll('.'.repeat(64),String.fromCharCode(0));std.out.puts(s.split('').map(c=>tab[c.charCodeAt(0)]).join(''));if(i+1<r.length)std.out.puts('m0a ');}}\n"
 return start+prog
hosts={'whenjs':host}
def register(reg):
 reg('movlang03','sun56003b',[],[("0[A] 41\nC[0] 0[A]",'A'),("0[0] 02\n0[2] 42\nC[#uniq] 0[0[0]]\nC[#uniq] 43",'BC'),("C[1] 'B'\nC[0] 'A'\nC[2] C[0]",'ABA'),("#macro hit #unfolds C[#uniq] 41 C[#uniq] 42 #end_macro hit hit",'ABAB')],'github.com/Y-Sulphuris/Movlang/tree/380a8eb0243b7d516bffc4efd60278971aeaee32')
