import re
def hpppl(s):
 assert s.endswith('\n')
 chunks=['"'+x+'"' if x[0] not in '\\\"\n\r\t' else 'CHAR('+str(ord(x))+')' for x in re.findall(r'[^"\\\n\r\t]+|.',s[:-1],re.S)]
 return 'EXPORT Relay()\nBEGIN\nPRINT('+('+'.join(chunks) or '""')+');\nEND;\n'
wrap={'hpppl':hpppl}
labels={'hpppl':['HPPPL','HP Prime procedural subset / CPython WASI']}
def register(reg):
 reg('hpppl','python',['-B','/tools/nova47b/prime.py'],[
 ('EXPORT SumN() BEGIN LOCAL S:=0; FOR I FROM 1 TO 6 DO S:=S+I; END; PRINT(S); END;','21\n'),
 ('EXPORT Calc() BEGIN LOCAL A:=2; PRINT("n="+(A+5*8)); END;','n=42\n'),
 ('EXPORT Loop() BEGIN FOR I FROM 65 TO 67 DO PRINT(CHAR(I)); END; END;','A\nB\nC\n'),
 (hpppl('hi "X"\\\nnext\n'),'hi "X"\\\nnext\n')],'rosettacode.org/wiki/Category:HPPPL')
