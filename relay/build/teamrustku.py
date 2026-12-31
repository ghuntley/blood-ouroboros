from json import dumps
def rick(s):
 return 'func main(integer argc,string array args) integer {print('+dumps(s,ensure_ascii=False)+');return 0;}\n'
wrap={'rick':rick}
labels={'rick':['Rick','Eubo0/rick']}
def register(reg):
 reg('rick',"teamrustku",[],[('func main(integer argc,string array args) integer {print(6*7);return 0;}', '42'), ('func main(integer argc,string array args) integer {print("Hi");return 0;}', 'Hi'), ('func main(integer argc,string array args) integer {print("a\\nb");return 0;}', 'a\nb')],'github.com/Eubo0/rick')
