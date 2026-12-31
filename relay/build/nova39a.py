import json
def encode(s):
    return 'puts(1,'+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'phix':encode}
labels={'phix':['Phix','Phix byte sequences and integer expressions / CPython WASI']}
controls=[
    ("puts(1,tagset(71,65,2))","ACEG"),
    ('string word = "Hello"\nputs(1,upper(word[2..4]) & 33)','ELL!'),
    ('sequence v = {65,66,67}\nputs(1,reverse(v))','CBA'),
    ('integer x = 6 * 7\nputs(1,x + 23)','A')]
bad='string x = 5\nputs(1,x)'
def register(reg):
    reg('phix','python',['-B','/tools/nova39a/phix.py'],controls,'phix.x10.mx/docs/html/puts.htm')
