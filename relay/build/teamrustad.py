import teamrusto
from json import dumps
def stackr(s):
 item=str.__new__(teamrusto.Generated,'"'+s+'" "" concat')
 item.target=s.target
 return item
def wren(s):
 return 'System.write('+dumps('"')+')\n'+teamrusto.wren(s)+'\nSystem.write('+dumps('" "" concat')+')'
wrap={'stackr':stackr,'wren':wren}
labels={'stackr':['Stackr','stackr-rs']}
def register(reg):
 reg('stackr','teamrustad',[],[('6 7 *','42'),('"hi" "!" concat','hi!')],'github.com/ericrobolson/stackr-rs')
