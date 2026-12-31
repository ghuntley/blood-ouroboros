import json
def encode(s):
 assert not any(ord(c)<32 and c not in '\n\t' for c in s)
 return 'WriteString('+json.dumps(s,ensure_ascii=False)+');\n'
wrap={'yacas':encode}
labels={'yacas':['Yacas','Independent Yacas numeric and I/O subset / CPython WASI']}
s='A"B\\C\t\n'
controls=[('Echo({"square", 2^4}); Echo({{2,3,5}});','square 16\n{2,3,5}\n'),('x:=CatalanNumber(5); Echo(x,x/12);','42 7/2\n'),('Echo(IsPrime(41),IsCoprime(14,21));','True False\n'),(encode(s),s)]
def register(reg):
 reg('yacas','python',['-B','/tools/atlas61c/yacas.py'],controls,'yacas.readthedocs.io/en/latest/reference_manual/io.html')
