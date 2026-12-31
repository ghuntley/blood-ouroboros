from goteaml import line
from json import dumps
def dive(s):
 t=line(s)
 assert '~dQ~' not in t
 t=dumps(t.replace('"','~dQ~'),ensure_ascii=False)[1:-1].replace("'",chr(92)+"'")
 return "print('"+t+"'.replace('~dQ~',repr('')[0]))\n"
def vsil(s):
 assert '"' not in s and '\n' not in line(s)
 return 'print "'+line(s)+'"\n'
def sigma(s):
 t=line(s)
 assert '//' not in t and '\n' not in t and not t.startswith('"') and not t.endswith('"')
 return 'BEGIN\nrob * from sigma\nyap("'+t+'")\nPERIOD\n'
wrap={'vsil':vsil,'sigma':sigma}
labels={'vsil':['VSIL','AtulDeshpande09/VSIL'],'sigma':['Sigma','kashsuks/Sigma']}
def register(reg):
 for n,f,t in [('vsil','v','print 50 - 10 + 2'),('sigma','s','BEGIN\nrob * from sigma\nyap(6 * 7)\nPERIOD')]:
  reg(n,'python',['-B','/tools/goteamfq/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
def jari(s):
 from goteamfo import jari as original
 return original(s).replace('=',chr(92)+'x3d')
