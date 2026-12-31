def smurf(s):
 return '"'+s.replace(chr(92),chr(92)*2).replace('"',r'\"').replace('\n',r'\n')+'"o\n'
wrap={'smurf':smurf}
labels={'smurf':['Smurf','Smurf string-stack interpreter on QuickJS']}
def register(reg):
 reg('smurf','qjs',['--std','--script','/tools/orbit55a.js'],[
 ('"test""s"p"s"gt"!" +o','est!'),('"ABC"hqo','"A"'),(r'"\"nested\"o"x"discard"o','nested'),
 (smurf('a"b\\c\n'),'a"b\\c\n')],'esolangs.org/w/index.php?title=Smurf&oldid=96090')
