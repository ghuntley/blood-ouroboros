from goteaml import line
def quillpat(s):
 t=line(s)
 assert '"' not in t and '<' not in t and '{' not in t
 return 'Relay: "'+t+'"\nEND\n'
wrap={'quillpat':quillpat}
labels={'quillpat':['Quill (ThePat02)','ThePat02/quill']}
def register(reg):
 reg('quillpat','goteamhgquillpat',[],[('GOTO here\nReader: "bad"\nLABEL here\nReader: "42"\nEND','42\n'),('Person: "Hello"\nFriend: "Bye"\nEND','Hello\nBye\n'),(quillpat('a\nb\n'),'a\nb\n')],'github.com/ThePat02/quill')
