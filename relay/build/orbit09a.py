def agena(s):
 assert s.endswith('\n') and not set('\\\r\n').intersection(s[:-1])
 return "print('"+s[:-1].replace("'","' & \"'\" & '")+"');\n"
wrap={'agena':agena}
labels={'agena':['Agena','Agena scalar expressions and loops / CPython WASI']}
tests=[('for i from 1 to 3 by 1 do print(i, i^2, i^3) od; i:\n','1 1 1\n2 4 8\n3 9 27\n4\n'),("s := 'a string'; print(s[3 to 6]); print('str' in s);\n",'stri\n3\n'),("x := 0; for i to 6 do x := x + 2*i od; if x = 42 then print(x) else print(0) fi;\n",'42\n'),(agena("a'b\"c\n"),"a'b\"c\n")]
def register(reg):
 reg('agena','python',['-B','/tools/orbit09a/agena.py'],tests,'agena.sourceforge.net/syntax.html')
