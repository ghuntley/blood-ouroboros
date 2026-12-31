def emit(s):
    assert s.isascii()
    text=s.replace('\\',r'\x005C').replace('"',r'\Q').replace('\n',r'\n').replace('\r',r'\x000D').replace('\t',r'\t')
    return '始于1.0\n书 “'+text+'”于一行\n终\n'
wrap={'cclolcode':emit}
labels={'cclolcode':['CCLOLCODE','CCLOLCODE integer and string statements / CPython WASI']}
negative='始于1.0\n书 未定义\n终\n'
def register(reg):
    reg('cclolcode','python',['-B','/tools/pulse57d.py'],[
       ('始于1.0\n吾有一物，名之曰甲，6也\n甲者，甲乘7也\n书 甲\n终\n','42\n'),
       ('始于1.0\n吾有一物，名之曰乙，“Hello”也\n书 续乙以“!”于一行\n终\n','Hello!'),
       (emit('X"\\abc\nY\t'),'X"\\abc\nY\t')],'esolangs.org/wiki/CCLOLCODE')
