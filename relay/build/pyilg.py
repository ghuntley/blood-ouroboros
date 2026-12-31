def lukylang(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'"\n'
wrap={'lukylang':lukylang}
labels={'lukylang':['Lukylang','notebookworrk-cyber/luckylang']}
def register(reg):
 reg('lukylang','python',['-B','/tools/pyilg/run.py'],[('n = 6\nprint n * 7\n','42\n'),(lukylang('A\nB\n'),'A\nB\n')],'github.com/notebookworrk-cyber/luckylang')
def hapy_single(s):
 import re
 assert s.endswith('\n') and '<<<|' not in s and '|>>>' not in s
 parts = re.split(r"""([{}#"'\n\r])""", s[:-1])
 args = ['chr(' + str(ord(x)) + ')' if i%2 else "'" + x.replace('\\','\\\\') + "'" for i,x in enumerate(parts)]
 return 'nuna(' + ' + '.join(args) + ');\n'
