import json
def ajsone(s):
    assert s.endswith('\n') and not s.startswith('=')
    return json.dumps({'x':s[:-1],'=x':{}},separators=(',',':'),ensure_ascii=False)+'\n'
wrap={'ajsone':ajsone}
labels={'ajsone':['Ajsone','Ajsone dynamic-scope evaluator / Python WASI']}
controls=[
('{"fact":{"=if":{"cond":{"=<=":{"in1":"=n","in2":1}},"then":1,"else":{"t":{"=-":{"in1":"=n","in2":1}},"=*":{"in1":"=n","in2":{"=fact":{"n":"=t"}}}}}},"=fact":{"n":5}}','120\n'),
('{"arr":[3,6,9],"=arr.at":{"offset":1}}','6\n'),
('{"a":7,"f":{"=*":{"in1":"=a","in2":"=b"}},"=f":{"b":6}}','42\n'),
(ajsone('abc"\\\nhello\n'),'abc"\\\nhello\n')]
def register(reg):
    reg('ajsone','python',['-B','/tools/orbit58a/ajsone.py'],controls,'www.quaxio.com/ajsone/')
