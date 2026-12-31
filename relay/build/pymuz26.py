from goteaml import line
def ul(s):
 t=line(s)
 assert '"' not in t
 return 'if 6 < 7 then "'+t+'"\n'
def wyrm_ul(s):
 t=line(s)
 assert t and t.isascii()
 x=t.replace(chr(92),chr(92)*2).replace('{',chr(92)+'{')
 x=x.replace(chr(92),chr(92)*2).replace("'",r"\'").replace('"',r'\x22').replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')
 return "= '"+x+"' + ''\n"
wrap={'ulang':ul}
labels={'ulang':['µLang (Sosnowicz)','igor-sosnowicz/ulang']}
def register(reg):
 reg('ulang','python',['-B','/tools/pymuz26/start.py'],[('6 * 7\n','42.0\n'),('9:30 - 8:00\n','1h30m\n'),(ul('abc\\q\n'),'abc\\q\n')],'github.com/igor-sosnowicz/ulang')
