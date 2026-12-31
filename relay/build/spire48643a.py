import json
def obj(s):
 assert s.endswith('\n') and '"' not in s and s.count('\n')==1
 return 'code.uses:iostudio\ncode.writeline.params:"'+s[:-1]+'"\ncode.writeline.execute\n'
def ss(s):
 assert s.endswith('\n') and '"' not in s and s.count('\n')==1
 return 'print "'+s[:-1]+'"\nnewln\n'
def rpos(s):
 assert s.endswith('\n') and '~' not in s and '\t' not in s
 return "]sys '~ =srcchr root "+' '.join('"'+x.replace(' ','~')+' disp' for x in s[:-1].split('\n'))+'\n'
def nap(s):
 return 'writeString("'+s.replace("'","''").replace('"',"'"+'"').replace('\n',"'n").replace('\t',"'t")+'")\n'
def asml(s):
 assert s.endswith('\n')
 return 'Main()\n    WriteLine('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def plut(s):
 return '(program 1.0.0 [(force (builtin trace)) (con string '+json.dumps(s,ensure_ascii=False)+' ) (con unit ())])\n'
wrap={'obj43':obj,'ss43':ss,'rpos43':rpos,'nap43':nap,'asml43':asml,'uplc43':plut}
def sas(s):
 assert s.endswith('\n') and s.isascii()
 def code(line):
  return 'put '+' byte(34) '.join("'"+x.replace("'","''")+"'" for x in line.split('"'))+';\n'
 return 'data _null_;\nfile relay lrecl=268435456;\n'+''.join(code(x) for x in s[:-1].split('\n'))+'run;\n'
wrap['sas']=sas
del wrap['ss43']
labels={
 'asml43':['Abstract State Machine Language','AsmL single-step Main, let and arithmetic / CPython WASI'],
 'rpos43':['RPOS','RPOS core stack and directory evaluator / CPython WASI'],
 'obj43':['Object (programming language)','Object IoStudio and integer memory subset / CPython WASI'],
 'nap43':['Napier88','Napier88 strings, bindings and scalar operations / CPython WASI'],
 'uplc43':['Untyped Plutus Core','UPLC lambda, application, delay and trace subset / CPython WASI']}
refs={'asml43':'www.csc.liv.ac.uk/~igor/COMP201/Lectures/AsmL2_Tutorial.pdf','rpos43':'esolangs.org/w/index.php?title=RPOS&oldid=37162','obj43':'esolangs.org/wiki/Object_(programming_language)','nap43':'archive.cs.st-andrews.ac.uk/papers/download/MBC%2B89a.pdf','uplc43':'github.com/aiken-lang/aiken/blob/main/crates/uplc/src/parser.rs'}
def oa(a,b):
 return f'code.uses:iostudio\ncode.create.integer:i\ncode.i.assign:{a}\ncode.create.integer:j\ncode.j.assign:{b}\ncode.i.open\ncode.j.add\ncode.writeline.params.save\ncode.writeline.execute\n'
def trace(t):return '(program 1.0.0 [(force (builtin trace)) '+t+' (con unit ())])'
tests={
 'obj43':[(oa(17,25),'42\n'),(oa(3,4),'7\n'),(obj('o\n'),'o\n')],
 'asml43':[('Main()\n    let a = 6\n    WriteLine(a * 7)','42\n'),('Main()\n    WriteLine(3 mod 2)','1\n'),(asml('a"b\n'),'a"b\n')],
 'rpos43':[('3 4 add dup mul disp','49\n'),("'a =v $v 'b join disp",'ab\n'),(rpos('a b_c\n'),'a b_c\n')],
 'nap43':[('let a = "one"\nwriteString(a ++ "two")','onetwo'),('let b = "xy"\nwriteString(b ++ b)','xyxy'),(nap("quote'\"\n"),"quote'\"\n")],
 'uplc43':[(trace('[(lam a [(builtin appendString) a a]) (con string "x")]'),'xx'),(trace('(force (delay (con string "now")))'),'now'),(plut('a\n'),'a\n')]}
bad={'obj43':'code.i.open','asml43':'Main()\n    WriteLine(v)','nap43':'writeString(missing)','uplc43':'(program 1.0.0 (force missing))','rpos43':'disp'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spire48643a/go.py',k],tests[k],refs[k])
