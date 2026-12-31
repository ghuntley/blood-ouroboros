def gaiman(s):
 assert s.endswith('\n') and '\nENDPART46' not in s and not any(line.startswith(' '*11) for line in s.split('\n'))
 return 'let text = <<<ENDPART46\n'+s+'ENDPART46\necho text\n'
wrap={'gaiman':gaiman}
labels={'gaiman':['Gaiman','Original Gaiman array, loop and terminal subset / CPython WASI']}
controls=[('let names = ["Sam","Bo"]\nfor n in names do\n echo "Hi $n"\nend\n','Hi Sam\nHi Bo\n'),('let x = [1,2,3]\nwhile x.length do\n echo x.pop()\nend\n','3\n2\n1\n'),('echo chr(67).toLowerCase()\n','c\n'),(gaiman('a"$\\n\nb\n'),'a"$\\n\nb\n')]
negative='echo unknownName\n'
def register(reg):
 reg('gaiman','python',['-B','/tools/comet46a.py'],controls,'github.com/jcubic/gaiman')
