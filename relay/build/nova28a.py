def encode(s):
    if '&' not in s:return '&'+s+'&'
    if '^' not in s:return '^'+s+'^'
    if '=' not in s:return '=x='+s+'=@x@'
    raise ValueError('no available DerpText literal delimiter')
wrap={'derptext':encode}
labels={'derptext':['DerpText','Original command and text store interpreter / CPython WASI']}
tests=[
 ('&abc&^123^','123abc'),
 ('=x=&z&=!x!&A&~x~','zAz'),
 ('&abc&@v@&def&@v@','abc'),
 ('=a=&abc&#a#=#a#&def&','abcdef'),
 ('&78978/7878&>/>78>','9/7878'),
 ('&a/a/b/a&</<a<','a//b/'),
 ('&12A12B&<<12<','AB'),
 ('!missing!@new@&X&','X'),
 (encode('a&b\n'),'a&b\n')]
def register(reg):
    reg('derptext','python',['-B','/tools/nova28a/derptext.py'],tests,'esolangs.org/w/index.php?title=DerpText&oldid=84597')
payload='a^&b\n'
bad=['?','&missing','>x>y>']
