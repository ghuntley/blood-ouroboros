from goteaml import line
def xcg(s):
 t=line(s)
 assert not t.endswith(chr(92)) and '\n' not in t and '\t' not in t
 t=t.replace(chr(92)+"n",chr(92)*2+"n").replace(chr(92)+"t",chr(92)*2+"t").replace(chr(92)+chr(39),chr(92)*2+chr(39)).replace(chr(34),chr(92)+chr(34))
 return 'print("'+t+'")\n'
wrap={'xcg':xcg}
labels={'xcg':['Xcg','Bg-cr/xcg-lang']}
def register(reg):
 reg('xcg','python',['-B','/tools/pymuz14/start.py'],[('x = 6\nprint(x * 7)\n','42\n'),('print("hello" + "!")\n','hello!\n'),(xcg('s\\tq"\\n\n'),'s\\tq"\\n\n')],'github.com/Bg-cr/xcg-lang')
