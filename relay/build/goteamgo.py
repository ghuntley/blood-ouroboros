from json import dumps
from goteaml import line
def trial(body):
 return 'FORM K-1.\nIN THE MATTER OF: relay.\nARTICLE 1.\n'+body+'\nADJOURN INDEFINITELY.\n'
def triallang(s):
 return trial('PROCLAIM '+dumps(line(s),ensure_ascii=False)+'.')
wrap={'triallang':triallang}
labels={'triallang':['triallang','lennrt/trial-lang']}
def register(reg):
 reg('triallang','goteamgotriallang',[],[(trial('LET IT BE RECORDED THAT n IS 6. PROCLAIM n TIMES 7.'),'42\n'),(trial('PROCLAIM "hello". PROCLAIM "world".'),'hello\nworld\n'),(triallang('a"b\nc\n'),'a"b\nc\n')],'github.com/lennrt/trial-lang')
