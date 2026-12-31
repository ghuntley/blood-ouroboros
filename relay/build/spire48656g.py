def encode(s):
    assert '』' not in s
    return 'サ『』『'+s+'』\n'
controls=[
    ('ウ六 七','42'),
    ('ア四 五\nシ『go』ゝ','go'*9),
    ('チヌ〔三 一 二〕『/』','1/2/3'),
    ('メネ『ABCd』','DCBA'),
    ('セり 一 三','bcd')]
negative='ア一'
labels={'kana':['Kana','Original Kana subset / CPython WASI']}
wrap={'kana':encode}
def register(reg):
    reg('kana','python',['-B','/tools/spire48656g/kana.py'],controls,'esolangs.org/w/index.php?title=Kana&oldid=170877')
