def encode(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27').replace('//',r'\x2f\x2f')
 return "print('"+body+"')\n"
wrap={'hainabaichuan':encode}
labels={'hainabaichuan':['海纳百川','Typed declarations, constants, parallel assignments subset / CPython WASI']}
t='x"//\'\n\\abc\n'
controls=[('var int 甲 = 6\nvar int 乙 = 7\n甲, 乙 = 乙, 甲\nprint(甲 * 10 + 乙)','76\n'),('constant const int n = 7\nprint(__LINE__ + n)','9\n'),('var list a = [2, 5, 9]\nprint(a[1:][-1]+parseInt("3"))','12\n'),(encode(t),t)]
negative='constant const int n = 7\nn = 1\n'
def register(reg):
 reg('hainabaichuan','python',['-B','/tools/pulse54d/hainabaichuan.py'],controls,'esolangs.org/w/index.php?title=%E6%B5%B7%E7%BA%B3%E7%99%BE%E5%B7%9D&oldid=151208')
