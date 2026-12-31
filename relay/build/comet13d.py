import re
def start13(s):
    assert s.isascii() and '\0' not in s
    return ' '.join(str(ord(a))+'PC' if a in ['\n','"'] else '"'+a+'" PS' for a in re.split('(["\n])',s) if a)+'\n'
wrap={'start13':start13}
labels={'start13':['*T','ApeKind typed register tape subset / CPython WASI']}
negative=('5! ?z (','unclosed block')
def register(reg):
 reg('start13','python',['-B','/tools/comet13d/start.py'],[
 ('s256!>42!<;PN','256'),
 ('2+ 3* ;PN','6'),
 ('7!5?>("yes":"no")PS','yes'),
 ('3![;PN 1-]','321'),
 (start13('a"b\n!\n'),'a"b\n!\n')
 ],'esolangs.org/w/index.php?title=*T&oldid=197842')
