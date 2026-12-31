def encode(s):
    assert '-' not in s and '\n' not in s
    return 'write{-'+s+'-}\n'
wrap={'oneline20':encode}
labels={'oneline20':['1line','1line expressions, typed variables and output subset / CPython WASI']}
controls=[('var{x-AB-}write{x}var{x+-CD-}write{x}','ABABCD'),
('write{|3+4*5|}','23'),
('write{var{x|876|}}','876'),
('write{-A-+-B-}write{|42|}','AB42')]
bad='write{-ab-+|5|}'
def register(reg):
    reg('oneline20','python',['-B','/tools/pulse20b.py'],controls,'esolangs.org/w/index.php?title=1line&oldid=108689')
