import re
def monky(s):
 assert s.isascii() and chr(0) not in s
 return ' '.join(str(ord(x))+' ,' if len(x)==1 else '"'+x+'" [ % ? ( , ] ) _' for x in re.split(r'(["\n\r])',s) if x)+'\n'
wrap={'monky':monky}
labels={'monky':['Monky','Independent Monky stack and control-flow subset / Python WASI']}
negative='5 [ 1 -'
def register(reg):
 reg('monky','python',['-B','/tools/comet53b/run.py'],[('4 [ . 1 - % ! ]','4321'),('7 6 * .','42'),('0 66 65 [ % ? ( , ] ) _','AB'),('5 5 = ? ( 33 , )','!'),(monky('hi "x"\n\\a\n'),'hi "x"\n\\a\n')],'esolangs.org/w/index.php?title=Monky&oldid=206172')
