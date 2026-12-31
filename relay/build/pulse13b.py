import re
def highasm(s):
 assert s.isascii()
 decl=[];code=[]
 for i,x in enumerate(re.split('(["\n])',s)):
  if not x:continue
  k='D'+str(i)
  decl.append(k+(' ARRAY(1): ['+str(ord(x))+']' if x in ['"','\n'] else ': "'+x+'"'))
  code.append('OUT ['+k+']')
 return '\n'.join(['VAR:',*decl,'END VAR','START:',*code,'HLT',''])
wrap={'highasm':highasm}
labels={'highasm':['High ASM','PSTF registers, stack and functions / CPython WASI']}
negative=('POP R2','empty stack')
def register(reg):
 reg('highasm','python',['-B','/tools/pulse13b/highasm.py'],[
 ('MOV R0, 5\nCALL f\nOUT R0\nHLT\nFUNC f:\nCMP R0, 1\nJLE base\nPUSH R0\nSUB R0, 1\nCALL f\nPOP R1\nMUL R0, R1\nRET\nbase:\nMOV R0, 1\nRET','120'),
 ('VAR n: 3\nloop:\nOUT [n]\nSUB [n], 1\nCMP [n], 0\nJNE loop','321'),
 ('VAR:\nA ARRAY(2): [79,75]\nEND VAR\nOUT [A]','OK'),
 (highasm('line "A"\n'),'line "A"\n')
 ],'esolangs.org/w/index.php?title=High_ASM&oldid=161464')
