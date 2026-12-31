from json import dumps
def farmscript(s):
 return 'if 2 is 2 then '+dumps(s,ensure_ascii=False)+' else "no"\n'
wrap={'farmscript':farmscript}
labels={'farmscript':['FarmScript','product-farm-farmscript + jsonlogic']}
def register(reg):
 reg('farmscript','teamrustcu',[],[('6 * 7','42.0'),('if 1 is 1 then "yes" else "no"','yes'),('if 1 > 2 then "x" else "Hi"','Hi')],'github.com/ayushmaanbhav/product-farm')
