from goteaml import line
def jabl(s):
 assert '"' not in s and '\n' not in line(s)
 return '{print("'+line(s)+'")}\n'
wrap={'jabl':jabl}
labels={'jabl':['JABL','jasoncabot/fabled-story-book']}
def register(reg):
 reg('jabl','goteambzjabl',[],[('{if (true) {print("a" + "b")} else {print("c")}}','ab\n'),(jabl('abc\n'),'abc\n')],'github.com/jasoncabot/fabled-story-book')
