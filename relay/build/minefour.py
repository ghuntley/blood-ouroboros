from json import dumps
D='__INSERT_TABLE__'
symbols='0123456789abcdefX'
class Program(str):pass
def encode(s):
 return s.translate({ord(c):f'5{i:02d}' for i,c in enumerate(symbols)})
def fourvr(s):
 assert s.isascii()
 chars=list(dict.fromkeys(symbols+s.replace(D,'')))
 assert len(chars)<=98
 init='3.69999'
 for i,c in enumerate(chars):
  n=ord(c)
  init+=f'6{i:02d}{n:02d}' if n<100 else f'698{n-99:02d}0{i:02d}9998'
 m={ord(c):f'5{i:02d}' for i,c in enumerate(chars)}
 return Program(init+D.join(x.translate(m) for x in s.split(D))+'4\n')
def eztarget(s):
 left,right=s[:-1].split(D)
 lines=['x = "'+D+'"']
 for old,new in zip(symbols,'ABCDEFGHIJKLMNOPQ'):
  lines.append(f'x = replace(x,"{old}","{new}")')
 for i,old in enumerate('ABCDEFGHIJKLMNOPQ'):
  lines.append(f'x = replace(x,"{old}","5{i:02d}")')
 lines.append('பதிப்பி "'+left+'" + x + "'+right+'"')
 return '\n'.join(lines)+'\n'
wrap={'fourvr':fourvr}
labels={'fourvr':['4','Vriskanon 4 / independent Python implementation']}
def register(reg):
 reg('fourvr','python',['-B','/tools/minefour/run.py'],[('3.60072601735005014','HI'),('3.600406010200200015024','*'),('3.600036010160265800502100000194','AAA'),(fourvr('Hello World!\n'),'Hello World!\n')],'esolangs.org/wiki/4')
