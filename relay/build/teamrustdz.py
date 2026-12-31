from json import dumps
def epholang(s):
 assert '#{' not in s
 return 'Output('+dumps(s,ensure_ascii=False)+')\n'
wrap={'epholang':epholang}
labels={'epholang':['EphoLang','ItsMeQuote/epholang']}
def register(reg):
 reg('epholang',"teamrustdz",[],[('Output(6*7)', '42'), ('Output("Hi")', 'Hi'), ('Output("a\\nb")', 'a\nb')],'github.com/ItsMeQuote/epholang')
