import arc53840a as arc
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def fire(c):
 if c in '\n",?':
  # Push an implicit zero, add a digit, then multiply and optionally
  # subtract. Skip each following pair's reverse targets on the jump.
  return {'\n':'00j+2j2*5+5*,,','"':'00j+4j4*9+9-2*2-,,',',':'00j+5j5*9+9-1*1-,,','?':'00j+7j7*9+9*,,'}[c]
 j='v' if c=='j' else 'j'
 return j+'"'+c+'",'+j+'""'+c+','
def enc(s):return s.translate({ord(c):fire(c) for c in set(s)})
class Camp(str):
 def replace(self,k,v,*args):
  if k==D:return enc(self.sheet.replace(D,v))+'?'
  return super().replace(k,v,*args)
def camp(t):
 x=Camp(D.join(enc(p) for p in t.split(D))+'?')
 x.sheet=t
 return x
def active(t):
 body=t.sheet.payload
 def q(s):return "'"+s.replace("'","''")+"'"
 lines=['<%','LOCAL cell,edge,i','DIMENSION emitters[128]']
 for c in sorted(set(body.replace(D,'')+A)):
  lines.append('emitters['+str(ord(c)+1)+'] = '+q(fire(c)))
 lines+=['cell = '+q(body),'edge = '+q(fire('+'))+' + REPLICATE('+q(fire('-'))+', LEN(cell)) + '+q(enc('+\n')),
    'oResponse.Write('+q(enc('GRID:\n'))+' + edge + '+q(fire('|'))+')',
    'FOR i = 1 TO LEN(cell)','oResponse.Write(emitters[ASC(SUBSTR(cell,i,1))+1])','ENDFOR',
    'oResponse.Write('+q(enc('|\n'))+' + edge + '+q('?')+')','%>']
 return '\n'.join(lines)
wrap={'camp54':camp}
labels={'camp54':['Campfire','Cyclic bidirectional jumps and twin stacks / C WASI']}
tests=[(enc('a,\n"?jvq1')+'?','a,\n"?jvq1'),('00j+5j5+.','5\n'),('00j+7j7*6+6*.','42\n'),('j"Q",j""Q,?','Q'),('# comment\n00j+8j8-5+5-.','3\n')]
extra=[('<%\nDIMENSION t[3]\nt[2] = 6\noResponse.Write(t[2]*7)\n%>','42'),('<%\noResponse.Write(ASC(SUBSTR(\'ABC\',2,1)))\n%>','66'),('<%\nFOR i = 1 TO 4\noResponse.Write(i)\nENDFOR\n%>','1234')]
def register(reg):
 reg('camp54','sky58054b',[],tests,'esolangs.org/w/index.php?oldid=51386')
 def change(k,vm,args,t,ref):
  if k=='active53840':reg(k,vm,['-B','/tools/sky58054b/active.py'],t+extra,ref)
 arc.register(change)
