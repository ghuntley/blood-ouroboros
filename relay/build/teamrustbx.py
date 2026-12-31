def ahk(s):
 t=chr(96)
 body=s.replace(t,t+t).replace('"',t+'"').replace('\n',t+'n').replace('\r',t+'r').replace('\t',t+'t')
 return 'FileAppend("'+body+'", "*")\n'
wrap={'ahk':ahk}
labels={'ahk':['AutoHotkey','ahk 0.9.17 (v2, console)']}
def register(reg):
 reg('ahk','teamrustbx',[],[('FileAppend(6*7, "*")','42'),('FileAppend("Hi", "*")','Hi')],'github.com/danalec/ahk')
