import json
def source(s):
    assert s.endswith('\n') and not any(c in s[:-1] for c in '\n;«»')
    return ':*(«'+s[:-1]+'»)¤\n'
def assert_ascii(s):
    return 'print '+json.dumps(s,ensure_ascii=True)+';\n'
wrap={'dotpeachy':source,'assert18':assert_ascii}
labels={'dotpeachy':['Dot-Peachy','Numeric and string variable interpreter / Python WASI']}
def register(reg):
    reg('dotpeachy','python',['-B','/tools/atlas18c/main.py'],[
       ('.: a 4, b 5¤\n:*(.0;_b;_1;unknown)¤\n','a 1 5 ?\n'),
       ('.: x 6, y 7¤\n:*(x*y;2+x)¤\n','42 8\n'),
       ('.∿ City=«New York»¤\n:*(.City;City;_0)¤\n','City New York New York\n'),
       (source('abc 123\n'),'abc 123\n')],'github.com/alex-ui/dtp/tree/846921ccfef2e255a347806527f9dd5b9c3ecc42')
