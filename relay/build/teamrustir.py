from json import dumps
def ramos(s):
 return 'print('+dumps(s,ensure_ascii=False).replace('#{',r'\#{')+')\n'
wrap={'ramos':ramos}
labels={'ramos':['Ramos','andrewaguiar/ramos']}
def register(reg):
 reg('ramos',"teamrustir",[],[('print("answer #{6 * 7}")', 'answer 42'), ('print("Hi")', 'Hi'), ('print("a\\nb")', 'a\nb')],'github.com/andrewaguiar/ramos')
