from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def jari(s):return 'v : '+q(s).replace('(',chr(92)+'x28')+'\nboliye v\n'
def swarna(s):return 'print('+q(s)+')\n'
def ngapak(s):return 'omong('+q(s)+')\n'
wrap={'jari':jari,'swarna':swarna,'ngapak':ngapak}
labels={'jari':['Jari','Mohammad-jari/jari-lang'],'swarna':['SWARNA','basanta-codexa/SWARNA'],'ngapak':['NGAPAK','saktiyr01-spec/NGAPAK']}
def register(reg):
 for n,f,t in [('jari','jrun','n : 6\nboliye n * 7'),('swarna','srun','let score = 7\nprint(score * 6)'),('ngapak','ngrun','n = 6\nomong(n * 7)')]:
  reg(n,'python',['-B','/tools/goteamfl/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
