from json import dumps
def renelle(s):return 'let text = '+dumps(s,ensure_ascii=False)+'\ntext\n'
def tunascript(s):return '@'+s.replace(chr(92),chr(92)*2).replace('@',chr(92)+'@')+'@\n'
wrap={'renelle':renelle,'tunascript':tunascript}
labels={'renelle':['Renelle','AlexStory/renelle'],'tunascript':['TunaScript','dekarrin/tunaq']}
def register(reg):
 reg('renelle','goteamdkrenelle',[],[('let x = 6\nx * 7','42'),(renelle('abc\n'),'abc\n')],'github.com/AlexStory/renelle')
 reg('tunascript','goteamdktunascript',[],[('6*7','42'),(tunascript('abc\n'),'abc\n')],'github.com/dekarrin/tunaq')
def golem(s):
 from goteamdi import golem as base
 t=base(s)
 assert '^' not in t and t.endswith(')\t\n')
 return t[:-3].replace('@','^')+".replace('^',(64).toChar()))\t\n"
