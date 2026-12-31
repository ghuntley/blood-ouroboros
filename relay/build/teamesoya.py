import json
def urayaha(s):
 assert s.endswith('\n')
 return 'イヤッハー('+json.dumps(s[:-1],ensure_ascii=False).replace('$',r'\$')+')\n'
wrap={'urayaha':urayaha}
labels={'urayaha':['URAYAHA','claudistcat/urayaha']}
def register(reg):
 reg('urayaha','python',['-B','/tools/teamesoya/main.py'],[('イヤッハー("Hello, World!")','Hello, World!\n'),('イヤッハー(ン・ル + ン・プ)','ン・ャ\n'),(urayaha('a "b" ${7}\n'),'a "b" ${7}\n')],'github.com/claudistcat/urayaha/tree/020bd0ccbb4c309e53cc03f607119d3b46878fec')
