def mnemonic(s):
 return "msg '"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"'\nend\n"
wrap={'mnemonic':mnemonic}
labels={'mnemonic':['Mnemonic','PASTUSEDBY/mnemonic']}
def register(reg):
 reg('mnemonic','teamrustfo',[],[("mov a, 6\nmul a, 7\nmsg a\nend\n",'42'),("msg 'Hi'\nend\n",'Hi'),("msg 'a\\nb'\nend\n",'a\nb')],'github.com/PASTUSEDBY/mnemonic')
