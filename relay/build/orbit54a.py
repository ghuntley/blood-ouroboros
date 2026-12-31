import json
def mqlfive(s):
 assert s.endswith('\n')
 return 'void OnStart() { Print('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'mqlfive':mqlfive}
labels={'mqlfive':['MQL5','Independent script and journal subset / CPython WASI']}
def register(reg):
 reg('mqlfive','python',['-B','/tools/orbit54a/mql.py'],[
 ('void OnStart(){int n=6; n*=7; Print("answer=",n);}','answer=42\n'),
 ('void OnStart(){string x="aB"; Print(x+"!",StrLen(x));}','aB!2\n'),
 ('void OnStart(){int a=2+3*4; Print(a); Print(IntegerToString(a+1));}','14\n15\n'),
 (mqlfive('hello "one"\\path\nnext\n'),'hello "one"\\path\nnext\n')],'www.mql5.com/en/docs/common/print')
