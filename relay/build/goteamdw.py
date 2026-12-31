from json import dumps
from goteaml import line
def kern(s):
 return 'module hello\nfunc main() -> i32 {\n print_str('+dumps(s,ensure_ascii=False)+')\n return 0i32\n}\n'
def yoruba(s):
 t=line(s)
 assert '"' not in t and chr(10) not in t
 return 'pe ko pelu "'+t+'" pa\n'
wrap={'kern':kern,'yoruba':yoruba}
labels={'kern':['kern','dshills/kern'],'yoruba':['Yorùbá','Ayobami0/yoruba']}
def register(reg):
 reg('kern','goteamdwkern',[],[('module hello\nfunc main() -> i32 {\n print_i64(6i64 * 7i64)\n return 0i32\n}\n','42'),(kern('abc\n'),'abc\n')],'github.com/dshills/kern')
 reg('yoruba','goteamdwyoruba',[],[('pe ko pelu 6 * 7 pa','42\n'),(yoruba('abc\n'),'abc\n')],'github.com/Ayobami0/yoruba')
