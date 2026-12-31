def ndklang(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'");\n'
wrap={'ndklang':ndklang}
labels={'ndklang':['NDK','ndk123-web/ndk-interpreter']}
def register(reg):
 reg('ndklang','python',['-B','/tools/pymmp45/run.py'],[('let mul = 6 * 7; print(mul);\n','42\n'),('let a = "x"; print(a);\n','x\n'),(ndklang("a'b\\n\n"),"a'b\\n\n")],'github.com/ndk123-web/ndk-interpreter')
