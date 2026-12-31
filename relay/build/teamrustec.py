from json import dumps
def brolang(s):
 assert s.endswith('\n')
 assert s.isascii()
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+') bro\n'
wrap={'brolang':brolang}
labels={'brolang':['BroLang','PrathamGhaywat/brolang']}
def register(reg):
 reg('brolang',"teamrustec",[],[('print(6*7) bro', '42\n'), ('print("Hi") bro', 'Hi\n'), ('print("a\\nb") bro', 'a\nb\n')],'github.com/PrathamGhaywat/brolang')
