def symboscript(s):
 assert "'" not in s and '\\n' not in s and not s.endswith('\\')
 return "return '"+s+"';\n"
wrap={'symboscript':symboscript}
labels={'symboscript':['SymboScript','symboscript-interpreter']}
def register(reg):
 reg('symboscript','teamrustde',[],[('return 6*7;','42'),('return "Hello"+"world";','Helloworld'),("return 'abc';","abc")],'github.com/artegoser/SymboScript')
