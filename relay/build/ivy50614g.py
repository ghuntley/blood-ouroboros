import spire48662a as old
def emit(s):
 assert not any(x in s for x in [' ','\n'])
 return ':!" '+s
def whizz(s):return old.whizz(s).removesuffix('\n')
controls=[('@"" A B','BA'),('# X Y " X','Y'),(':&" ha','haha'),(emit('text'),'text')]
negative='@ only'
labels={'geharrewar14':['Geharrewar','Independent subset interpreter / CPython WASI']}
wrap={'geharrewar14':emit}
def register(reg):reg('geharrewar14','python',['-B','/tools/ivy50614g/main.py'],controls,'esolangs.org/w/index.php?title=Geharrewar&oldid=36103')
