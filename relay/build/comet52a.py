def append(s):
 assert '"' not in s and '\n' not in s and len(s)>1
 return 'start,"":a,b\na,"'+s[:1]+'":\nb,"'+s[1:]+'":\n\nstart\n'
def mirc_no_lf(s):
 from nova52a import mircscript
 return mircscript(s).removesuffix('\n')
wrap={'append':append}
labels={'append':['Append','Original FIFO command interpreter / CPython WASI']}
controls=[('a,"X":b,c\nb,"B":d\nc,"C":\nd,"D":\n\na,c\n','XCBCD'),('go,"":b,b\nb,"!":\n\ngo,go\n','!!!!'),(append('Zx Y'),'Zx Y')]
negative='a,"":missing\n\na\n'
def register(reg):
 reg('append','python',['-B','/tools/comet52a/run.py'],controls,'esolangs.org/wiki/Append')
