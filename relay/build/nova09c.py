import re
def uyj_safe(s):
    rows=['USE: STRINGPRINT']
    for x in re.split(r'([{}\n\r\x60n|])',s):
        if not x:continue
        if len(x)==1 and x in '{}\n\r\x60n|':
            rows.append('PRINT THE CHARACTER WITH THE ASCII VALUE '+str(ord(x)))
        else:
            rows.append('PRINT THE STRING '+chr(96)*2+x+chr(96)*2)
    return '\n'.join(rows)+'\nEND THIS PROGRAM\n'
def flkl(s):
    assert s.endswith('\n') and 'n' not in s and '|' not in s
    return ''.join('f'+line+'|ap' for line in s[:-1].split('\n'))+'\n'
wrap={'flkl':flkl,'uyjhmnn':uyj_safe}
labels={'flkl':['Flkl','Salmmanfred row machine / CPython WASI']}
tests=[
 ('fhello world|ap','hello world\n'),
 ('f9|am2ap','7\n'),
 ('f3|al1anpm1ae0|2al1anq','3\n2\n1\n'),
 ('fabc|am1ap','abc\n')]
def register(reg):
    reg('flkl','python',['-B','/tools/nova09c/flkl.py'],tests,'esolangs.org/w/index.php?title=Flkl&oldid=83559')
