from teamrustbb import emit,Generated,encoders,rego as base
from json import dumps
def spyglys(s):
 assert '"' not in s
 item=str.__new__(Generated,'"'+s+'"+""')
 item.target=s.target
 return item
def rego(s):
 return 'concat("",['+dumps('"')+','+base(s).strip()+','+dumps('"+""')+'])\n'
wrap={'spyglys':spyglys,'rego':rego}
encoders['spyglys']=emit
labels={'spyglys':['Spyglys','spyglys']}
def register(reg):
 reg('spyglys','teamrustbp',[],[('"ab"+"cd"','abcd'),('"hi"','hi')],'github.com/brewingweasel/spyglys')
