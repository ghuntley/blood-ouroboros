def turing(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return 'put "'+text+'"\n'
wrap={'turing':turing}
labels={'turing':['Turing','Structured Turing console subset / CPython WASI']}
def register(reg):
 reg('turing','python',['-B','/tools/nova00c/turing.py'],[
 ('var n : int := 1\nfor i : 1 .. 5\nn := n * i\nend for\nput n','120\n'),
 ('for decreasing j : 3 .. 1\nput j ..\nend for\nput "!"','321!\n'),
 ('var x := "hello" % length\nif length(x)=5 then\nput x,skip,chr(65)\nelse\nput 0\nend if','hello\nA\n'),
 ('put 15 div 7, " ", 15 mod 7','2 1\n'),
 (turing('x\\y"z\n\n'),'x\\y"z\n\n')],'research.cs.queensu.ca/home/cordy/pub/downloads/tplus/Turing_Report.pdf')
