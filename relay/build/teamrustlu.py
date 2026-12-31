from json import dumps
def argo(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{','\\{')+');\n'
wrap={'argo':argo}
labels={'argo':['Argo','Erick-arch-bit/Argo-Lang']}
def register(reg):
 reg('argo',"teamrustlu",[],[('let x=6; print(tipo(x),x*7);', 'entero 42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/Erick-arch-bit/Argo-Lang')
