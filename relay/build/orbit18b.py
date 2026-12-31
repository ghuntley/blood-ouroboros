import re
def source(s):
    code=[]
    for x in re.split(r'(["\n])',s):
        if x:
            code.append('>.#'+str(ord(x))+'#' if x in ('"','\n') else '>."'+x+'"')
    return ''.join(code)+'\n'
wrap={'sot':source}
labels={'sot':['SoT','Stack of Tapes / Python WASI']}
def register(reg):
    reg('sot','python',['-B','/tools/orbit18b/main.py'],[
        ('>.\x60>*#6##7#','*'),
        ('%"B"%"A">.\x60<&%%','BA'),
        ("=x=<a'x'\x60<='x'#65#>>'x'\x60<='x'#66#><'x'>.>='x'>>'x'>.>='x'",'AB'),
        ('%"ok"/D^>.%>.%?.>."no"','okok'),
        (source('Hello "there"!\n'),'Hello "there"!\n')
    ],'esolangs.org/w/index.php?title=SoT&oldid=96938')
