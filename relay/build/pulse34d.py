def program(body):
    return ('#include<windows.h>\n#include<basicext.h>\nassume CS:code, DS:data, SS:stack, QS:queue\n'
        +'data block\ndef dup 32 0\ndata endb\nstack block\ndef dup 128 0\nstack endb\nqueue block\ndef dup 32 0\nqueue endb\n'
        +'code block\nstart:\n'+body+'\nmov ic 9\next 33\ncode endb\nend start\n')
def encode(s):
    import re
    return program('\n'.join('wrt '+str(ord(p)) if p in ('"','\r','\n','\t') else 'out "'+p+'"' for p in re.split('(["\r\n\t])',s) if p))
wrap={'mtcasm':encode}
labels={'mtcasm':['Micron Turiŋ-Complete Aßembly Laŋuage','Micron Turing-Complete Assembly register, stack and queue interpreter / CPython WASI']}
controls=[
 (program('mov ra, 3\nagain:\nsay ra\nsub ra, 1\ncmp ra, 0\njne again'),'321'),
 (program('pbk 65\npft 66\nppf\nwrt qr\nppb\nwrt qr'),'BA'),
 (program('mov ra, 7\npsh ra\nmov ra, 0\npop rb\nmul rb, 6\nsay rb'),'42'),
 (encode('a\n"\\'),'a\n"\\')]
def register(reg):
 reg('mtcasm','python',['-B','/tools/pulse34d/run.py'],controls,'esolangs.org/w/index.php?title=Micron_Turi%C5%8B-Complete_A%C3%9Fembly_La%C5%8Buage&oldid=164599')
