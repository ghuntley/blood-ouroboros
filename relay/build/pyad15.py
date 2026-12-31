from json import dumps
def clarity(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'clarity':clarity}
labels={'clarity':['Clarity','theeteeshrimp/clarity']}
def register(reg):
 reg('clarity','python',['-B','/tools/pyad15/run.py'],[('fn double(n: Int) -> Int:\n return n * 2\nend\nprint(double(21))','42\n'),('print("hi" ++ "!")','hi!\n'),(clarity('a"b\n{x}\n'),'a"b\n{x}\n')],'github.com/theeteeshrimp/clarity')
