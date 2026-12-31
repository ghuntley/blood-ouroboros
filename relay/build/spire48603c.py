import json
def encode(s):
    assert s.endswith('\n')
    return '输出('+json.dumps(s[:-1]).replace('/','\\u002f').replace(chr(96),'\\u0060')+')\n'
wrap={'wenshu':encode}
labels={'wenshu':['文枢','Independent Wenshu localized arithmetic and control-flow evaluator / CPython WASI']}
def register(reg):
 reg('wenshu','python',['-B','/tools/spire48603c/main.py'],[
 ('数 是 3\n当 数 > 0：\n    输出(数)\n    数 是 数 减 1','3\n2\n1\n'),
 ('甲 是 5\n如果 甲 < 2：\n    输出("小")\n否则：\n    输出(甲 乘 3 加 1)','16\n'),
 ('对于 x 于 [1,2,3]：\n    输出(x 幂 2)','1\n4\n9\n'),
 (encode('hi/"\n字\n'),'hi/"\n字\n')],'esolangs.org/w/index.php?title=%E6%96%87%E6%9E%A2&oldid=188348')
