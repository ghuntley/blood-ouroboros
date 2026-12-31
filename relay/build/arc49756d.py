import json
def encode(s):
    q=json.dumps(s,ensure_ascii=False)
    for c in '();#]':q=q.replace(c,'\\u%04x'%ord(c))
    return 'DO WRITE "<sout>" '+q
controls=[
    ('DO MATERIALIZE $4 ^2\nDO $4 ^2: 67\nDO $4 ^1: 65\nDO WRITE "<sout>" $4','AC'),
    ('DO MATERIALIZE %6\nDO %6: 87\nDO MATERIALIZE $1 ^1\nDO $1 ^1: %6\nDO WRITE "<sout>" $1','W'),
    ('DO MATERIALIZE $1 ^3\nDO $1 ^1: 72\nDO $1 ^3: $1 ^1\nDO $1 ^2: 65\nDO WRITE "<sout>" $1','HAH'),
    (encode('two\nlines'),'two\nlines')]
negative='DO MATERIALIZE $1 ^1\nDO $1 ^2: 65'
labels={'ltmcb':['LTMCBCBYCII','Original LTMCBCBYCII subset / CPython WASI']}
wrap={'ltmcb':encode}
def register(reg):
    reg('ltmcb','python',['-B','/tools/arc49756d/ltmcb.py'],controls,'esolangs.org/w/index.php?title=LTMCBCBYCII&oldid=169316')
