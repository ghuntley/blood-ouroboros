def nevermind(s):
 assert s.endswith('\n') and '*44' not in s and not any(x.startswith('$') for x in s.splitlines())
 return ''.join('print,'+line.replace(',','*44')+'\n' for line in s[:-1].split('\n'))
wrap={'nevermind':nevermind}
labels={'nevermind':['Nevermind','Comma-delimited interpreter / Python WASI']}
def register(reg):
 reg('nevermind','python',['-B','/tools/orbit19b/main.py'],[
 ('make,x,0\nloop,7\n make,x,$x,+,6\nendloop\nprint,$x','42\n'),
 ('make,a,Hello*44\nmake,b,$a,++, World!\nprint,$b','Hello, World!\n'),
 ('make,x,2\nif,$x,>,0\n loop,2\n  print,$x\n endloop\nendif','2\n2\n'),
 (nevermind('a,b\nhi\n'),'a,b\nhi\n')
 ],'esolangs.org/w/index.php?title=Nevermind&oldid=194312')
