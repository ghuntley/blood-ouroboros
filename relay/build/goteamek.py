from json import dumps
from goteaml import line
def m28(s):
 t=dumps(line(s))[1:-1]
 # Every original literal double quote is encoded as \" by json.dumps.
 t=t.replace(chr(92)+'"',chr(92)+'u0022')
 for ch in "'{}":
  t=t.replace(ch,chr(92)+'u'+format(ord(ch),'04x'))
 t=t.replace('  ',(chr(92)+'u0020')*2)
 return "(print '"+t+"')"
def intent(s):
 assert not any(x in s for x in ['"',chr(10),'{',chr(0)])
 return 'module hello version "1.0.0"; function emit() returns String { return "'+s+'"; }\n'
wrap={'intent':intent}
labels={'intent':['Intent','lhaig/intent + wazero']}
def register(reg):
 reg('intent','goteamekintent',[],[('module hello version "1.0.0"; entry function main() returns Int { return 6 * 7; }','42'),(intent('abc'),'abc')],'github.com/lhaig/intent')
