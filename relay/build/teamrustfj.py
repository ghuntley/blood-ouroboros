from json import dumps
def corten(s):
 assert '{' not in s and '}' not in s
 return 'print('+dumps(s,ensure_ascii=False)+');'
wrap={'corten':corten}
labels={'corten':['Corten','kr4b/Corten']}
def register(reg):
 reg('corten',"teamrustfj",[],[('print(6*7);', '42'), ('print("Hi");', 'Hi'), ('print("a\\nb");', 'a\nb')],'github.com/kr4b/Corten')
