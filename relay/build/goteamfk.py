from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def qapla(s):return 'ghItlh '+q(s)+';\n'
def kasha(s):return 'vuga '+q(s)+'\n'
def renixx(s):return 'print('+q(s).replace('{',chr(92)+'{')+')\n'
def gandu(s):return 'Jai Shree Ram shuru kar { bol('+q(s)+') } Jai Hind\n'
wrap={'qapla':qapla,'kasha':kasha,'renixx':renixx,'gandu':gandu}
labels={'qapla':["Qapla'",'Glitchedneuron/klingon-language'],'kasha':['KashaLang','kashatech250-cpu/kasha-lang'],'renixx':['Renixx','sigmovart-jpg/renixx'],'gandu':['Gandu','userbot4323/gandu-lang']}
def register(reg):
 for n,f,t in [('qapla','qrun','ghItlh 6 * 7;'),('kasha','krun','vuga 6 * 7'),('renixx','rrun','print(6 * 7)'),('gandu','grun','Jai Shree Ram\nshuru kar {\n bhai n = 6\n bol(n * 7)\n}\nJai Hind')]:
  reg(n,'python',['-B','/tools/goteamfk/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
