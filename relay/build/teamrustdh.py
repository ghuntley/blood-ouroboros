from json import dumps
def oqx(s):return '['+dumps(s,ensure_ascii=False)+'] first {}\n'
wrap={'oqx':oqx}
labels={'oqx':['OQX','oqx']}
def register(reg):
 reg('oqx','teamrustdh',[],[('["Hi","bye"] first {where $it=="bye"}','bye'),('["Hi"] first {}','Hi'),('["a\\nb"] first {}','a\nb')],'github.com/omgbase/omgbase')
