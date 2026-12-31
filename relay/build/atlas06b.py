import json
def dongbei(s):
    assert s.endswith('\n')
    return '嘀咕：“'+json.dumps(s[:-1])[1:-1]+'”。\n'
wrap={'dongbei':dongbei}
labels={'dongbei':['Dongbei','Dongbei arithmetic and string subset / CPython WASI']}
controls=[
('「甲」装6加3乘4。嘀咕：「甲」减5。','13\n'),
('唠唠：“东北”有几个坑、“个字”。','2个字\n'),
('嘀咕：（4加3）乘6。嘀咕：“甲乙”的老大。','42\n甲\n'),
(dongbei('a\n\\b"c\t”你好\n'),'a\n\\b"c\t”你好\n')]
def register(reg):
    reg('dongbei','python',['-B','/tools/atlas06b/dongbei.py'],controls,'github.com/zhanyong-wan/dongbei/tree/d36def3d423d7f5481d2afa44cf8390e24d0f179')
