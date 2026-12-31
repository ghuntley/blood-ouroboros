def program(src):
    n=src.count('\n')+3
    return '(0,0)+'+str(n)+'\n'+src+'\n'+str(n)+'/0=\n'
def emit(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '{' not in s
    return program('5--001\n+1&001:\n'+s+'1&001*')
wrap={'numflow':emit}
labels={'numflow':['Numflow','Numflow numbered blocks, loops, print and arithmetic / CPython WASI']}
var='5--002\n+1&002:\n=a&i\na=7\n1&002*\n'
show='5--001\n+4&001:\nvalue={a}\n4&001*'
controls=[(program(var+show),'value=7\n'),(program(var+'5--006\n+2&006:\na = a * 6\n2&006*\n'+show),'value=42\n'),(program(var+'5--009\n+2&009:\n009=2\n'+show+'\n5--009\n2&009*'),'value=7\nvalue=7\n'),(emit('a\n'),'a\n')]
bad=['(0,0)+7\n7/0=',program(show),program('5--001\n+1&002:\nt\n1&002*')]
def register(reg):
    reg('numflow','python',['-B','/tools/spire48617d/blocks17.py'],controls,'esolangs.org/w/index.php?title=Numflow&oldid=208481')
