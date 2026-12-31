from goteaml import line
from json import dumps
def pyvertex(s):
 t=line(s)
 assert not any(c in t for c in '\n\r\t')
 return 'print '+dumps(t,ensure_ascii=False)+'\n'
def pywhisper(s):return 'whisper '+dumps(line(s),ensure_ascii=False)+'\n'
def pyzen(s):return '.include <zenout> zenout.console('+dumps(line(s),ensure_ascii=False)+');\n'
wrap={'pyvertex':pyvertex,'pywhisper':pywhisper,'pyzen':pyzen}
labels={'pyvertex':['Vertex (Ugochi56)','Ugochi56/Vertex'],'pywhisper':['Whisper (Ibrahim)','ibrahim787898m/whisper-lang'],'pyzen':['ZenLang (Krishna)','kr1shnaakhurana/zenlang']}
def register(reg):
 for n,f,t in [('pyvertex','vx','let x = 6\nprint x * 7\n'),('pywhisper','wh','hey whisper, remember that x is 6\ntell me x * 7\n'),('pyzen','ze','.include <zenout> x = 6; zenout.console(x * 7);\n')]:
  reg(n,'python',['-B','/tools/pymuz3/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\\c\n'),'a"b\\c\n')],'github.com/'+labels[n][1])
