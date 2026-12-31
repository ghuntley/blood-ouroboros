from json import dumps
def atsharp(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Algorithme Essai\nDebut\nEcrire('+dumps(s,ensure_ascii=False)+')\nFin\n'
wrap={'atsharp':atsharp}
labels={'atsharp':['AT#','Bacem-Abidi/algo-interpreter']}
def register(reg):
 reg('atsharp',"teamrustfw",[],[('Algorithme Essai\nDebut\nEcrire(6*7)\nFin', '42\n'), ('Algorithme Essai\nDebut\nEcrire("Hi")\nFin', 'Hi\n'), ('Algorithme Essai\nDebut\nEcrire("a\\nb")\nFin', 'a\nb\n')],'github.com/Bacem-Abidi/algo-interpreter')
