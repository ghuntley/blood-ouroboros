from goteaml import line
from json import dumps
def oceanlang(s):
 return 'tui.println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'oceanlang':oceanlang}
labels={'oceanlang':['Tunascript (mayveiscous)','mayveiscous/tunascript']}
def register(reg):
 reg('oceanlang','goteamhboceanlang',[],[('catch n = 6\ntui.println(n*7)','42\n'),('swim twice(n: number): number\n serve n+n\nshore\ntui.println(twice(21))','42\n'),(oceanlang('a"b\nc\n'),'a"b\nc\n')],'github.com/mayveiscous/tunascript')
