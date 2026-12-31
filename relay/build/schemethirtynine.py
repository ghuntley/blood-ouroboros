def gofe(s):
 assert s.isascii()
 return 'y!'.join('"'+x.replace('\\','\\\\').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+'"' if x else '' for x in s.split('"'))
wrap={'gofe':gofe}
labels={'gofe':['Gofe','Scheme register interpreter']}
def register(reg):
 reg('gofe','qjs',['--std','--script','/tools/schemethirtynine/gofe.js'],[
 ('6&s7Ms.','42 '),
 ('/13/&d/14/&D#d!#D!','AB'),
 ('/13/&q/14/&q#q!#q!','AB'),
 ('+3[.St]','3 2 1 '),
 ('0$"yes"|"no")','no'),
 (gofe('hi"there\\\n'),'hi"there\\\n')],
 'github.com/none-None1/Gofe')
