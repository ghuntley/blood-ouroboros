from json import dumps
def sevra(s):
 return 'derive output = '+dumps(s,ensure_ascii=False)+'\n'
wrap={'sevra':sevra}
labels={'sevra':['Sevra','carloslfu/sevra-lang']}
def register(reg):
 reg('sevra',"teamrusthv",[],[('entity Bin { units: Int } let bin = Bin { units: 7 } derive output = bin.units * 6', '42'), ('derive output = "Hi"', 'Hi'), ('derive output = "a\\nb"', 'a\nb')],'github.com/carloslfu/sevra-lang')
