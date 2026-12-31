from goteaml import line
def tamte(s):
 t=line(s)
 assert all(x not in t for x in ["'",chr(92),chr(10)])
 return "sollu '"+t+"';\n"
wrap={'tamte':tamte}
labels={'tamte':['TE (Tamil)','SureshS03/TE_Programming_Language']}
def register(reg):
 reg('tamte','python',['-B','/tools/goteamex/terun.py'],[('en x = 6 * 7; sollu x;','42\n'),(tamte('abc\n'),'abc\n')],'github.com/SureshS03/TE_Programming_Language')
def minko(s):
 assert '\n' not in line(s)
 t=''.join('"$O\''+str(ord(c))+'\'O"' if c in ['"',"'"] else c for c in line(s))
 return '"'+t+'"$O91+O.\n'
