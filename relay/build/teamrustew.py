from json import dumps
def scatter(s):
 assert s.endswith('\n')
 s=s[:-1]
 return ''+dumps(s,ensure_ascii=False)+' print\n'
wrap={'scatter':scatter}
labels={'scatter':['Scatter','cmbartschat/scatter-lang']}
def register(reg):
 reg('scatter',"teamrustew",[],[('6 7 * print', '42\n'), ('"Hi" print', 'Hi\n'), ('"a\\nb" print', 'a\nb\n')],'github.com/cmbartschat/scatter-lang')
