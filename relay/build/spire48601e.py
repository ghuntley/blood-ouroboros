def emit(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
 return "file f; putclose f '"+s[:-1].replace("'", """',"'",'""")+"';\n"
wrap={'gams':emit}
labels={'gams':['GAMS','GAMS scalar arithmetic, for loop and put-file evaluator / CPython WASI']}
controls=[('file f; scalar x /6/; x=x*7; putclose f x:0:0;','42\n'),('file out; scalar i; for(i=1 to 3, put out i:0:0;);','123'),("file out; putclose out 'ab'/ 'cd';",'ab\ncd\n'),(emit("ag'uel\n"),"ag'uel\n")]
def register(reg):reg('gams','python',['-B','/tools/spire48601e.py'],controls,'www.gams.com/latest/docs/UG_Put.html')
