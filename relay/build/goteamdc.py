from goteaml import line
def app(expression):
 return 'app demo\n  title "Example"\n\nroute home\n  path /\n  view\n    page title='+expression+'\n'
def kiln(s):
 assert '"' not in s and chr(10) not in line(s)
 return app('"'+line(s)+'"')
wrap={'kiln':kiln}
labels={'kiln':['Kiln','chrisnordrum/kiln']}
def register(reg):
 reg('kiln','goteamdckiln',[],[(app('(6 * 7)'),'42\n'),(kiln('abc\n'),'abc\n')],'github.com/chrisnordrum/kiln')
