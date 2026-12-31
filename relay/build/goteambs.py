from goteaml import line
from json import dumps
def vexlang(s):
 assert '$'+'{' not in s
 return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'vexlang':vexlang}
labels={'vexlang':['VEX','hmZa-Sfyn/vex-lang']}
def register(reg):
 reg('vexlang','goteambsvexlang',[],[('print(6*7)','42\n'),(vexlang('a"b\\c\n'),'a"b\\c\n')],'github.com/hmZa-Sfyn/vex-lang')
def vex_single(s):
 t=line(s)
 assert '@@DQV@' not in t and '@@SQV@' not in t and '$'+'{' not in t
 t=t.replace('"','@@DQV@').replace("'","@@SQV@").replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')
 quote="json.stringify('')[0]"
 apostrophe="json.parse("+quote+"+'\\\\u0027'+"+quote+")"
 return "print('"+t+"'.replace('@@DQV@',"+quote+").replace('@@SQV@',"+apostrophe+"))\n"
wrap['vexlang']=vex_single
