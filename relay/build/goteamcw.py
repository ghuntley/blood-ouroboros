from goteaml import line
from json import dumps
def program(s):return 'HAI ME TEH FUNCSHUN MAIN\nI CAN HAS STDIO?\nSAYZ WIT '+s+'\nKTHXBAI\n'
def objective(s):return program(dumps(line(s),ensure_ascii=False))
wrap={'objectivelol':objective}
labels={'objectivelol':['Objective-LOL','bjia56/objective-lol']}
def register(reg):
 reg('objectivelol','goteamcwobjectivelol',[],[(program('6 TIEMZ 7'),'42\n'),(objective('abc\n'),'abc\n')],'github.com/bjia56/objective-lol')
