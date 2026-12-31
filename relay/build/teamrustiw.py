from json import dumps
def mer(s):
 return 'print &'+dumps(s,ensure_ascii=False)+'\nreturn\n'
wrap={'mer':mer}
labels={'mer':['Mer','catapillie/mer-proto']}
def register(reg):
 reg('mer',"teamrustiw",[],[('var x = 6\ndebug x * 7\nreturn', '42\n'), ('print &"Hi"\nreturn', 'Hi'), ('print &"a\\nb"\nreturn', 'a\nb')],'github.com/catapillie/mer-proto')
