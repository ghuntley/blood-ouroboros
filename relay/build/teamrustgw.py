def mluva(s):
 assert s.endswith('\n')
 value=s[:-1].replace(chr(92),chr(92)*2).replace("'",chr(92)+"'").replace('\n',r'\n')
 return "Void main() {\n print('"+value+"')\n}\n"
wrap={'mluva':mluva}
labels={'mluva':['Mluva','MikulasBar/mluva']}
def register(reg):
 reg('mluva','teamrustgw',[],[("Void main() {\n let n = 42\n print(n)\n}\n","42\n"),("Void main() {\n print('hello')\n}\n","hello\n"),("Void main() {\n print('a\\nb')\n}\n","a\nb\n")],'github.com/MikulasBar/mluva')
