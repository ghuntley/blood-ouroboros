from goteaml import line
def basicly(s):
 assert '//' not in s and '\n' not in line(s)
 return "write('"+line(s)+"')\n"
wrap={'basicly':basicly}
labels={'basicly':['Basicly','ImmBoored01/Basicly-1.0']}
def register(reg):
 reg('basicly','python',['-B','/tools/goteamgg/b.py'],[('n = 6\nmodify n * 7\nwrite(n)','42.0\n'),("n = 12\nwrite(v'Hello {n}')",'Hello 12\n')],'github.com/ImmBoored01/Basicly-1.0')
