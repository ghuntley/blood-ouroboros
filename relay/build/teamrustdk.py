from json import dumps
def merustmar(s):return 'ရေး('+dumps(s,ensure_ascii=False)+')\n'
wrap={'merustmar':merustmar}
labels={'merustmar':['Merustmar','codewiththiha/merustmar']}
def register(reg):
 reg('merustmar','teamrustdk',[],[('ရေး(၆*၇)','42'),('ရေး("Hi")','Hi'),('ရေး("a\\nb")','a\nb')],'github.com/codewiththiha/merustmar')
