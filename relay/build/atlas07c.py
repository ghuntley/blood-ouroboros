def ngs(s):
    assert s.isascii() and s.endswith('\n')
    body=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
    return "echo('"+body+"')\n"
wrap={'ngs':ngs}
labels={'ngs':['NGS','NGS array pipelines and partial application subset / CPython WASI']}
controls=[
('echo([1,2,3].map(X*4).join("::"))\n','4::8::12\n'),
('a = (1...10).filter(X<5)\necho(a.sum())\n','10\n'),
('echo((1...5).filter(X%2==1).map(X*X).join(","))\n','1,9,25\n'),
("word='test'\necho(word+'!')\n",'test!\n'),
(ngs("a'b$5\\c\nnext\n"),"a'b$5\\c\nnext\n")]
def register(reg):
    reg('ngs','python',['-B','/tools/atlas07c/ngs.py'],controls,'github.com/ilyash/ngs/tree/73a215d5e6432c198253bc4b989020efe0755b4d')
