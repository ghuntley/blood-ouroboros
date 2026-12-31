import re
def source(s):
    values=[]
    for piece in re.split(r'(["\n])',s):
        if piece:
            values.append('NEXT' if piece=='\n' else '34' if piece=='"' else '"'+piece+'"')
    return 'TELL '+' '.join(values)+'\n'
wrap={'comehere':source}
labels={'comehere':['Come Here','Smjg Come Here / Python WASI']}
def register(reg):
    reg('comehere','python',['-B','/tools/orbit18c/main.py'],[
    ('10 CALL 3 n\nCOME FROM 10 + SGN n\nTELL "X" NEXT\n11 CALL n - 1 n','X\nX\nX\n'),
    ('CALL 16961 msg\nTELL msg NEXT','AB\n'),
    ('CALL "A" a\nCALL a + 1 b\nTELL b "!" NEXT','B!\n'),
    (source('a"b\nc\n'),'a"b\nc\n')],'esolangs.org/w/index.php?title=Come_Here&oldid=31583')
