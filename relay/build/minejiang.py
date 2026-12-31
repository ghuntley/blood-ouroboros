from json import dumps
def jiangjunling(s):
 assert s.endswith('\n')
 return '报 '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'jiangjunling':jiangjunling}
labels={'jiangjunling':['将军令 (Jiangjunling)','jiangjun-ling/jiangjunling-lang']}
def register(reg):
 reg('jiangjunling','python',['-B','/tools/minejiang/run.py'],[('报 6 * 7\n','42\n'),('报 "你好"\n报 10 - 3\n','你好\n7\n'),(jiangjunling('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/jiangjun-ling/jiangjunling-lang/tree/72943b33184bc4bab505c787bc3c29e022e2ceb3')
