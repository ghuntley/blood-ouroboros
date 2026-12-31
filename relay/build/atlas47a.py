import re
def encode(s):
    assert s.isascii()
    # Keep ordinary text literal and protect interpolation characters.
    parts=re.split(r'(["$@%;\x27\x00-\x1f\x7f])',s)
    return ''.join(('Chr('+str(ord(v))+')' if i%2 else '"'+v+'"')+'\n'
                   for i,v in enumerate(parts) if v)
wrap={'kixtart':encode}
labels={'kixtart':['KiXtart','Local KiXtart console expression subset / CPython WASI']}
controls=[
 ('$msg = "abc"\nUCase($MSG) + Chr(32) + Left($msg,2)\n','ABC ab'),
 ("$n = 3 + 2\nRight('Testing',$n) + LCase('GO') ; comment\n",'stinggo'),
 ('Chr(Asc("A")+1) + Chr(Len("abc")+64)\n','BC'),
 (encode('"@abc $x %VAR%\n'),'"@abc $x %VAR%\n')]
def register(reg):
    reg('kixtart','python',['-B','/tools/atlas47a/kix.py'],controls,'sysadminmosaic.ru/_media/kixtart/kix2010_453.pdf')
