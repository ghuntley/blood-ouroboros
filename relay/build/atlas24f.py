D='__INSERT_TABLE__'
_table={n:'OUT '+str(n)+'\n' for n in range(128)}
def expand(s):
    assert s.isascii()
    return s.translate(_table)
class Program(str):pass
def encode(s):
    program=Program(D.join(expand(part) for part in s.split(D)))
    program.target=s
    return program
def gdscript(s):
    # Keep table data out of the fixed statement runs, then materialize one instruction per byte.
    import atlas46a
    original=s.target
    symbols=set(original+'0123456789abcdefX')
    reserved=set('OUT 0123456789\n') & symbols
    def atom(c):
        return '"'+c+'"' if 32<=ord(c)<127 and c not in '"\\' else 'char('+str(ord(c))+')'
    first=atlas46a.json.dumps(original)
    entries=['var text = '+first]
    for c in sorted(reserved):
        entries.append('text = text.replace('+atom(c)+', char('+str(ord(c)+128)+'))')
    for c in sorted(symbols):
        old=chr(ord(c)+128) if c in reserved else c
        entries.append('text = text.replace('+atom(old)+', "OUT '+str(ord(c))+'" + char(10))')
    entries.append('printraw(text)')
    return atlas46a.script(*entries)
wrap={'pointy':encode}
labels={'pointy':['Pointy','Independent Pointy pointer and jump interpreter / CPython WASI']}
controls=[
 ('CPY 65 1\nCPY 1 2\nINC *2\nOUT **2\n','B'),
 ('CPY 3 1\nLBL loop\nDEC 1 done\nOUT 65\nDEC 0 loop\nLBL done\nOUT 33\n','AAA!'),
 ('CPY 72 9\nDEC 9 escape\nOUT *9\nLBL escape\nOUT 10','G\n'),
 ('CPY 2 1\nCPY 97 *1\nOUT *2\n','a'),
 (encode('Go!\n'),'Go!\n')]
def register(reg):
    reg('pointy','python',['-B','/tools/atlas24f/pointy.py'],controls,'esolangs.org/wiki/Pointy')
