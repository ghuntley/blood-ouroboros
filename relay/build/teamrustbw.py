import teamrustl,json
def coda(s):
 assert '"' not in s
 t=str.__new__(teamrustl.Generated,'print("'+s+'")')
 t.target=s.target
 return t
def jq(s):
 return json.dumps('print("')+'+('+teamrustl.jq(s)+')+'+json.dumps('")')
def qalam(s):
 assert s.endswith('\n') and '~q' not in s
 return 'bolo replace("'+s[:-1].replace('"','~q')+'","~q",substr("'+chr(92)+'"",1,1));\n'
def bitsy(s):
 assert '\n' not in s and s.startswith("'") and s.endswith("'")
 return '{cycle\n - '+s+'\n}'
teamrustl.encoders['coda']=teamrustl.node
wrap=dict(coda=coda,jq=jq,qalam=qalam,bitsyscript=bitsy)
labels={'qalam':['Qalam','qalam'],'coda':['Coda','coda-runtime'],'bitsyscript':['Bitsy Script','bitsy-script']}
def register(reg):
 reg('qalam','teamrustbw',['qalam'],[('rakho x = "A"; bolo x + "B";','AB\n'),('bolo substr("abc",1,1);','b\n')],'github.com/ammar-ahmed22/qalam')
 reg('coda','teamrustbw',['coda'],[('print(6*7)','42'),('let a = "abc"\nprint(a)','abc')],'github.com/alternative-rbx/coda')
 reg('bitsyscript','teamrustbw',['bitsyscript'],[('{say 6 * 7}','42'),('{a = 14}{say a}','14')],'github.com/orsinium-labs/bitsy-script')
