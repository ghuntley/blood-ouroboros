from json import dumps
def nodestract(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'import english from translate\nimport print from nio\nprint('+dumps(s,ensure_ascii=False)+')\n'
wrap={'nodestract':nodestract}
labels={'nodestract':['NodeStract','AlfaDragon04/nodestract']}
def register(reg):
 reg('nodestract',"teamrusthd",[],[('import * from translate\nimport * from nio\n\nlet x = 10\ncrea y = 20\n\nif (x == 10) {\n    stampa("Mixed English/Italian let-crea OK")\n}\n\nse (y == 20) {\n    print("Mixed English/Italian if-se OK")\n}\n', 'Mixed English/Italian let-crea OK\nMixed English/Italian if-se OK\n'), ('import english from translate\nimport print from nio\nprint("Hi")', 'Hi\n'), ('import english from translate\nimport print from nio\nprint("a\\nb")', 'a\nb\n')],'github.com/AlfaDragon04/nodestract')
