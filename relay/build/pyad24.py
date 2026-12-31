from json import dumps
def darktower(s):
 return 'fn main() { print('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'darktower':darktower}
labels={'darktower':['Dark Tower Language','jcampbell1870/dark-tower']}
def register(reg):
 reg('darktower','python',['-B','/tools/pyad24/run.py'],[('fn main() { print(6*7); }','42'),('fn main() { print(3+2); }','5'),(darktower('a"b\nc\n'),'a"b\nc\n')],'github.com/jcampbell1870/dark-tower')
