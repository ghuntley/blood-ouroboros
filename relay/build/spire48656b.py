import json
def encode(s):
    return json.dumps(s,ensure_ascii=False)+' message def;\nmessage var;\n'
controls=[
    ('2 sub 9 n def;\nn var;\n','7'),
    ('"ok" text def;\n3 loopstart:\ntext var;\nloopend;\n','okokok'),
    ('4 x def;\n4 equals x if:\n6 mul x res def;\nres var;\nendif;\n','24'),
    ('"YES" y def;\n"NO" n def;\n0 equals 1 if:\ny var;\nelse:\nn var;\nendelse;\nendif;\n','NO')]
negative='1 if:'
labels={'syncin':['Syncin','Original Syncin subset / CPython WASI']}
wrap={'syncin':encode}
def register(reg):
    reg('syncin','python',['-B','/tools/spire48656b/syncin.py'],controls,'esolangs.org/w/index.php?title=Syncin&oldid=96956')
