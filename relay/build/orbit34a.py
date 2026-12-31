import re
def program(body,decl=''):
    return 'module Relay;\n'+decl+'begin\n'+body+'\nend Relay.\n'
def zonnon(s):
    assert s.endswith('\n') and '\\' not in s
    calls=[]
    for line in s[:-1].split('\n'):
        args=[('%02XX'%ord(t) if t in ("'",'"') else "'"+t+"'") for t in re.findall(r"""['"]|[^'"]+""",line)]
        calls.append('writeln('+','.join(args)+')' if args else 'writeln')
    return program(';\n'.join(calls))
wrap={'zonnon':zonnon}
labels={'zonnon':['Zonnon','Original scalar module subset / Python WASI']}
tests=[(program('x := 7; y := 6*x; writeln(y:2)','var x,y: integer;\n'),'42\n'),(program('b := 2*2=4; writeln(b:4)','var b: boolean;\n'),'true\n'),(program("write(41X); writeln(8 mod 3:1)"),'A2\n')]
def register(reg):
    reg('zonnon','python',['-B','/tools/orbit34a/zonnon.py'],tests,'zonnon.org/files/Zonnon-Language-Report_v03r01_35_y051214.pdf')
