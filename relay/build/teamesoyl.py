import re,json
def mplnc(s):
 assert not re.search(r'\\[nrt"]',s)
 return 'start { print '+json.dumps(s,ensure_ascii=False)+'; } end\n'
wrap={'mplnc':mplnc}
labels={'mplnc':['MPL (ncndi)','willow385/ncndi']}
def register(reg):
 reg('mplnc','python',['-B','/tools/teamesoyl/main.py'],[('start { int x = 6; print x * 7; } end','42'),(mplnc('abc "hello"\n'),'abc "hello"\n')],'github.com/willow385/ncndi/tree/585b84db0de29e939ee79e80a06b02f5413c3cf7')
