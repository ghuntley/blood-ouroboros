import json
def emit(s):
    return 'o('+json.dumps(s).replace('&',r'\u0026').replace('{',r'\u007b')+')'
wrap={'noname2':emit}
labels={'noname2':['NONAME2','NONAME2 arithmetic and direct/indirect register calls / CPython WASI']}
controls=[('=(50,x)-(x,8,y)o(y)','42'),('/(36,4,b)o(b)','9'),('=(5,x)n(x,0,y)o(y)','1'),('=(4,a)=(a,b)n(b,6,c,1)o(c)','-5'),(emit('A"z\n{b}'),'A"z\n{b}')]
bad=['o(unbound)','/(1,0,a)','o("unterminated)']
def register(reg):
    reg('noname2','python',['-B','/tools/spire48617c/calls.py'],controls,'esolangs.org/w/index.php?title=NONAME2&oldid=208174')
