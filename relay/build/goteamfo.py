from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def xiaonai(s):return '打印('+q(s)+')\n'
def patatapp(s):return 'mash '+q(s)+'\n'
def zephyr(s):return 'print '+q(s)+';\n'
def abilang(s):
 assert '"' not in s
 return 'FLEX "'+line(s)+'"\n'
def jari(s):
 t=q(s)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27').replace('(',chr(92)+'x28')
 return "v : '"+t+"'\nboliye v\n"
wrap={'xiaonai':xiaonai,'patatapp':patatapp,'zephyr':zephyr,'abilang':abilang}
labels={'xiaonai':['小奈','xiaonai01/xiaonai-lang'],'patatapp':['patata++','matthewro7263-hub/patata-plus-plus'],'zephyr':['Zephyr','Anoushka210/zephyr-lang'],'abilang':['AbiLang','Riicko-19/abiLang']}
def register(reg):
 for n,f,t in [('xiaonai','xrun','函数 乘法(a, b)\n    返回 a * b\n结束\n打印(乘法(6, 7))'),('patatapp','prun','spud n = 6\nmash n * 7'),('zephyr','zrun','if (false) { print 1; } elif (true) { print 6 * 7; }'),('abilang','arun','FLEX 6 * 7')]:
  reg(n,'python',['-B','/tools/goteamfo/'+f+'.py'],[(t,'42\n'),(wrap[n]('ab\nc\n'),'ab\nc\n')],'github.com/'+labels[n][1])
