def emit(s):
 assert not any(c in s for c in ['«','»']) and not s.startswith(' ') and not s.endswith(' ')
 import re
 lines=[]
 for x in re.findall(r'[^\\]+|\\',s):
  x=x.replace('\n',r'\s').replace('\t',r'\h')
  lines.append('Imprimer «'+(' ' if x.startswith(' ') else '')+x+(' ' if x.endswith(' ') else '')+'»\n')
 return ''.join(lines)
wrap={'coeur06':emit}
labels={'coeur06':['Langage de programmation du cœur','Independent French declaration, arithmetic and output evaluator / QuickJS']}
def register(reg):
 reg('coeur06','qjs',['--std','--script','/tools/spire48606c.js'],[
 ('Déclarer une variable appelée A\nMettez A à 7\nImprimer A + 35','42'),
 ('Déclarer une variable appelée prénom\nMettez prénom à « Jo »\nImprimer prénom\nImprimer «!\\s»','Jo!\n'),
 ('Imprimer 5 + 6 * 2\nImprimer Vrai','17Vrai')
 ],'esolangs.org/wiki/Langage_de_programmation_du_c%C5%93ur')
bad=[b'Imprimer x',b'Imprimer 2 +',b'?']
