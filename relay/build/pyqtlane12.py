import json
def cognate(s):
 assert s.endswith('\n')
 return 'Print the message '+json.dumps(s[:-1],ensure_ascii=False)+';\n'
wrap={'cognate':cognate}
labels={'cognate':['Cognate','Independent Cognate subset / CPython WASI']}
def register(reg):
 s="a\"'\\b\ncd\n"
 reg('cognate','python',['-B','/tools/pyqtlane12/cognaterun.py'],[('Def Foo as (+ 1); Print If == 5 Foo 4 then "ok" else "bad";\n','ok\n'),('Let Value be 8; Print the answer + 2 * 5 Value;\n','42\n'),('Do (Let X be 19; Put - 2 X); Print "!";\n','17!\n'),(cognate(s),s)],'github.com/cognate-lang/cognate/tree/bcd9a304ec70cf496f3c234a1121773dabb7af48')
