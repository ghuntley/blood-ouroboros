from goteaml import line
from json import dumps
def whenlang(s):
 return 'main:\n    print('+dumps(line(s),ensure_ascii=False)+')\n    break\n'
def vesna(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+'),\n'
def urmom(s):
 t=line(s)
 return 'println('+dumps(t,ensure_ascii=False).replace(chr(36),r'\x24').replace(" ",r"\x20")+')\n'
wrap={'whenlang':whenlang,'vesna':vesna,'urmom':urmom}
labels={'whenlang':['WHEN','PhialsBasement/WHEN-Language'],'vesna':['Vesna','youakasakura-YAS/vesna-py'],'urmom':['Urmom Lang','deathlegionteamlk/urmom-lang']}
def register(reg):
 reg("xost","python",["-B","/tools/pymuz17/xo.py"],[("int x = 6\nint x *= 7\n%out var x\n","42\n"),("string t = hello\n%out var t\n","hello \n"),(xost("xyz\n"),"xyz\n")],"github.com/IstsPrograms/Xost")
 reg('whenlang','python',['-B','/tools/pymuz17/when/start.py'],[('main:\n    print(6 * 7)\n    break\n','42\n'),('x = 7\nmain:\n    when x > 3:\n        print(x + 8)\n    break\n','15\n'),(whenlang('A"b\nq\n'),'A"b\nq\n')],'github.com/PhialsBasement/WHEN-Language')
 reg('vesna','python',['-B','/tools/pymuz17/ve.py'],[("x = '6',\nprint(x * '7'),\n","'42'\n"),('print("ab" + "cd"),\n','abcd\n'),(vesna('x"q\nline\n'),'x"q\nline\n')],'github.com/youakasakura-YAS/vesna-py')
 reg('urmom','python',['-B','/tools/pymuz17/ur.py'],[('let n = 6\nprintln(n * 7)\n','42\n'),('println("ab" + "cd")\n','abcd\n'),(urmom('a"b\n'),'a"b\n')],'github.com/deathlegionteamlk/urmom-lang')
def xost(s):
 t=line(s)
 assert t.split()==[t]
 return '%out const '+t+'\n'
wrap.update(xost=xost)
labels['xost']=['Xost','IstsPrograms/Xost']
