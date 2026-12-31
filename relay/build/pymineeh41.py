import re
def golfish(s):
    assert '`' not in s
    specials={'"':"'\"'",'\n':'a','\r':'d'}
    return ''.join(specials.get(x,'"'+x+'"') for x in re.split('(["\n\r])',s) if x)+'rH\n'
wrap={'golfish':golfish}
labels={'golfish':['Gol><>','Sp3000/Golfish']}
files={'golfish':'run'}
samples={'golfish':[('67*n;','42'),('"!dlroW ,olleH"H','Hello, World!'),("'r3d*H","'r3d*H")]}
def register(reg):
    reg('golfish','python',['-B','/tools/pymineeh41/run.py'],samples['golfish'],'github.com/Sp3000/Golfish')
