from json import dumps
def stalch(s):
 return ''+dumps(s,ensure_ascii=False)+' ->\n'
wrap={'stalch':stalch}
labels={'stalch':['Stalch','LFalch/stalch']}
def register(reg):
 reg('stalch',"teamrustet",[],[('6 7 * ->', '42'), ('"Hi" ->', 'Hi'), ('"a\\nb" ->', 'a\nb')],'github.com/LFalch/stalch')
