from goteaml import line
def novajeff(s):
 q=chr(34) if chr(34) not in s else chr(39)
 assert q not in s
 return 'print('+q+line(s)+q+')\n'
wrap={'novajeff':novajeff}
labels={'novajeff':['Nova (MrJeff1)','MrJeff1/nova']}
def register(reg):
 reg('novajeff','goteamhsnovajeff',[],[('print(6*7)\n','42\n'),('x=7\nprint(x)\n','7\n'),(novajeff('a"b\nc\n'),'a"b\nc\n')],'github.com/MrJeff1/nova')
