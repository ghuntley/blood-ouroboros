import re
def emit(s):
 parts=[]
 for chunk in re.split(r'([\n\r|])',s):
  if chunk:parts.append(str(ord(chunk))+' @chr write' if chunk in '\n\r|' else '|'+chunk+'| write')
 return ' '.join(parts)+'\n'
wrap={'vfusl':emit}
labels={'vfusl':['VFUSL','Independent VFUSL block interpreter / QuickJS']}
def register(reg):
 reg('vfusl','qjs',['--std','--script','/tools/pulse06a.js'],[
 ('6 7 * print','42\n'),
 ('[ : * ] square create 5 square exec print','25\n'),
 ('|X| @ord 1 + @chr write','Y'),
 ('1 2 > [ |true| print ] [ |false| print ] <--?','false\n'),
 ('n 3 define [ n 0 > ] [ n write |n| n 1 - define ] whl','321'),
 ('9 2 / print 7 3 % print','4.5\n1\n'),
 (emit('Hi|\n!'),'Hi|\n!')
 ],'github.com/AlmostGalactic/VFUSL/blob/HEAD/VFUSL.py')
bad=[b'|unfinished',b'1 +',b'5 exec']
