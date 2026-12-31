import json
def xxl(s):
    assert s.endswith('\n')
    return json.dumps(s[:-1],ensure_ascii=False)+' show;\n'
wrap={'xxl':xxl}
labels={'xxl':['xxl','Independent XXL verb and vector subset / CPython WASI']}
controls=[
('2 + 3 * 4 str show;','20\n'),
("1,2,3 as 'ages; ages each {x * 7} sum str show;",'42\n'),
("""'ages is (41,6,2); ages rev first str show;""",'2\n'),
('1,2,3 each {x str,"!"} join "/" show;','1!/2!/3!\n'),
(xxl('x\\z"y\nabcdef\n'),'x\\z"y\nabcdef\n')]
def register(reg):
    reg('xxl','python',['-B','/tools/atlas22c/xxl.py'],controls,'github.com/tlack/xxl/tree/58991190bb05faa86e07086cbb70029297d4333c')
