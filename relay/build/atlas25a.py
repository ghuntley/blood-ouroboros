"""StackX. Alternate Unicode pushes and numeric tokens for special characters."""
import re

def emit(s):
    assert '\0' not in s
    pieces = re.findall(r'[^"\r\n]+|["\r\n]', s)
    return ''.join((' '+str(ord(x))+' ') if x in ('"', '\r', '\n') else '"'+x+'"' for x in pieces)+' 0r,@z\n'

wrap={'stackx':emit}
labels={'stackx':['StackX','Local StackX subset / CPython WASI']}
def register(reg):
    reg('stackx','python',['-B','/tools/atlas25a/run.py'],[
        ('6 7*#z','42'),
        ('3(:#j)@z','321'),
        ('65Aa,a i,z','AB'),
        ('"ab"r,,z','ab'),
        ('2 2e(89,)?z','Y'),
        (emit('R"\\X\nQ'),'R"\\X\nQ')],'esolangs.org/wiki/StackX')
