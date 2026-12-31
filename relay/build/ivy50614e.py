import json
def emit(s):
 assert s.endswith('\n')
 return 'const main := fn => {\n  print('+json.dumps(s[:-1])+');\n};\n'
controls=[('let x := 6 * 7;\nprint(x);','42\n'),('let msg := "yes";\nprint(msg & "!");','yes!\n'),('for i in 0..3 => {\n print(i);\n}','0\n1\n2\n'),(emit('Hello\nthere\n'),'Hello\nthere\n')]
negative='let x := "hello";\nprint(x * 2);'
labels={'calibre14':['Calibre','Independent subset interpreter / CPython WASI']}
wrap={'calibre14':emit}
def register(reg):reg('calibre14','python',['-B','/tools/ivy50614e/main.py'],controls,'github.com/CodersCreative/calibre-lang/blob/5182fbe074e6f5e12d5df4d2e4c4a5f8a7715c56/README.md')
