def riff(s):
    assert s.endswith('\n') and '\0' not in s
    t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('#','\\#').replace('\n','\\n').replace('\r','\\r')
    return 'print("'+t+'")\n'
wrap={'riff':riff}
labels={'riff':['Riff','riff-lang/riff']}
def register(reg):
    reg('riff','lane45riff',[],[('print(-2**4)\n','-16\n'),('fn twice(n) { return 2*n }\nprint(twice(21))\n','42\n'),(riff('a"\\b\n#haha #{n}\n'),'a"\\b\n#haha #{n}\n')],'github.com/riff-lang/riff/tree/bee170683976285c8013fcd6e1f964e14236cbd9')
