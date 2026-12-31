import json,re
def docker(s):return 'FROM alpine\nRUN ["printf","%s",'+json.dumps(s)+']\n'
def csp(s):return 'channel out : Seq(Char)\nMAIN = out!'+json.dumps(s)+' -> SKIP\n'
def assign(s):return 'int main(){printf("%s",'+json.dumps(s)+');return 0;}\n'
def dual(s):
 pieces=re.split(r'(\\{8,})',s)
 if len(pieces)==1:return json.dumps(s)+'0+*+\n'
 return ''.join(json.dumps(p[0])+'$L'+str(len(p))+'$L*O' if i%2 else json.dumps(p)+'$LO' for i,p in enumerate(pieces) if p)+'\n'

def pl(s):return "begin writeStr '"+s.removesuffix('\n').replace("'","''")+"'"+('; writeChar 10' if s.endswith('\n') else '')+' end.\n'
def wario(s):return 'Set Prompt to '+json.dumps(s)+'\n'
wrap={'docker42':docker,'csp42':csp,'assign42':assign,'pl42':pl,'wario42':wario,'dual42':dual}
labels={k:[label,desc+' / CPython WASI'] for k,label,desc in zip(wrap,['Dockerfile','CSP','Assignless','PL/0','Wariolang','DDuuaall'],['Offline Dockerfile ENV and exec-form RUN with in-memory builtins','CSPM deterministic channel trace projection','Assignless first-order recursive procedures','PL/0 straight-line arithmetic and pl0c I/O','Wariolang actions, variables and conditional blocks','DDuuaall paired scalar stack'])}
refs=dict(zip(wrap,['docs.docker.com/reference/dockerfile/','cocotec.io/fdr/manual/cspm/definitions.html','esolangs.org/wiki/Assignless','github.com/ibara/pl0c','esolangs.org/wiki/Wariolang','esolangs.org/wiki/DDuuaall']))
controls={
'docker42':[(docker('a"b\n'),'a"b\n'),('FROM alpine\nENV A=abc\nENV B=$A$A\nRUN ["printenv","B"]','abcabc\n'),('FROM alpine\nRUN ["printf","%04d","7"]','0007')],
'csp42':[(csp('hi'),'hi'),('channel out : Int\nMAIN = out!(6*7) -> SKIP','42'),('channel out : Seq(Char)\nP = out!"b" -> SKIP\nMAIN = out!"a" -> P','ab')],
'assign42':[(assign('a%'),'a%'),('void f(int n){printf("%d",n);if(n<3)f(n+1);}int main(){f(1);return 0;}','123'),('int main(){printf("%d",6*7);return 0;}','42')],
'dual42':[(dual('a'),'a'),('6$L7$L*','42'),('"abc"O','cba')],
'pl42':[(pl("x'y\n"),"x'y\n"),('var x; begin x := 6; writeInt x * 7 end.','42'),('begin writeChar 60 + 5 end.','A')],
'wario42':[(wario('hi'),'hi'),('Set x to 5\nWhen x is 5:\nSet Prompt to x\nEnd','5'),('Action a:\nSet Prompt to "y"\nSet x to On\nEnd\nSet x to Off\nUntil x is On:\nCall a\nEnd','y')]}
negative=dict(zip(wrap,['FROM alpine\nRUN ["missing"]','channel out : Int\nMAIN = out!"x" -> SKIP','int main(){x=2;}','begin writeInt y end.','Set Prompt to Missing','+']))
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/arc49742a.py',k],controls[k],refs[k])
