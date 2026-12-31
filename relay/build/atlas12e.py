import re
def encode(s):
 assert s.isascii() and s.endswith('\n')
 parts=re.findall(r'[^"\\\x00-\x1f]+|.',s[:-1],re.S)
 atoms=['@Char('+str(ord(t))+')' if t[0] in '"\\' or ord(t[0])<32 else '"'+t+'"' for t in parts]
 return '@Implode('+(':'.join(atoms) or '""')+';"")\n'
wrap={'atformula':encode}
labels={'atformula':['@Formula','Lotus Notes Formula expression subset / Python WASI']}
controls=[
 ('letters := @Char(65:97:56); @Implode(letters;"-")\n','A-a-8\n'),
 ('x:=6; y:=7; @If(x*y = 42; "answer " + @Text(x*y); "no")\n','answer 42\n'),
 ('a := "blue":"green"; @Implode(@UpperCase(a); ", ")\n','BLUE, GREEN\n'),
 ('@Elements("x":"y":"z")\n','3\n'),
 (encode('A\\B\n"Q"\tZ\n'),'A\\B\n"Q"\tZ\n')]
def register(reg):
 reg('atformula','python',['-B','/tools/atlas12e/formula.py'],controls,'en.wikipedia.org/wiki/Formula_language')
