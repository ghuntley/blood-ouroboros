from json import dumps
from goteaml import line
def ease(s):return 'output('+dumps(line(s),ensure_ascii=False)+')\n'
def lolisp(s):return '(println '+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'ease':ease,'lolisp':lolisp}
labels={'ease':['EASE','Anderson0420code/EaseLang'],'lolisp':['lo','AlexStory/lo']}
def register(reg):
 reg('ease','goteamdtease',[],[('n = 6\noutput(n * 7)','42\n'),(ease('abc\n'),'abc\n')],'github.com/Anderson0420code/EaseLang')
 reg('lolisp','goteamdtlolisp',[],[('(println (* 6 7))','42\n'),(lolisp('abc\n'),'abc\n')],'github.com/AlexStory/lo')
