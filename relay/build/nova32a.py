"""Sreg string walks. No source escapes in string operands."""
import re
def encode(s):
 assert s.isascii() and '\x00' not in s
 text=[]
 for i,run in enumerate(re.findall(r'\S+|\s',s)):
  if run.isspace():
   text.append('&& C\n'+'1+ C\n'*ord(run)+'.. C\n')
  else:
   text.append(f'&& A\n!! l{i}\n1+ A\n~~ B |A {run}\n>> B 0\n:: d{i}\n.. B\n:: l{i}\n!! d{i}\n')
 return ''.join(text)
wrap={'sreg':encode}
labels={'sreg':['Sreg','Six-register interpreter / Python WASI']}
controls=[
 ('1+ A\n'*7+'1+ B\n'*10+'** A B A\n1+ A\n1+ A\n.. A\n1+ A\n.. A','HI'),
 ('~~ A 2 aB\n1+ B\n-- A B C\n.. C\n++ C B D\n.. D','AB'),
 ('~~ A 1 B\n1+ B\n1+ B\n// A B C\n^^ D C\n.. D\n1- D\n.. D','! '),
 ('!! start\n1+ E\n~~ F |E MNO\n>> F 0\n:: end\n.. F\n:: start\n!! end','MNO'),
 ('~~ B 1 Z\n>> B 1\n.. B\n>> B |B\n.. B','Z'),
 (encode('T O\n"@#'),'T O\n"@#')]
bad=['1- A','// A B C','1+ A\n1+ B\n1+ B\n// A B C',':: absent','1+ G','-- A B Z']
def register(reg):reg('sreg','python',['-B','/tools/nova32a/sreg.py'],controls,'esolangs.org/w/index.php?title=Sreg&oldid=109416')
