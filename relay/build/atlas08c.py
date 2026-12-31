def skill(s):
    assert s.isascii() and '\0' not in s
    return 'printf("%s" "'+s.translate({i:'\\%03o'%i for i in [*range(1,32),34,92,127]})+'")\n'
wrap={'cadenceskill':skill}
labels={'cadenceskill':['Cadence SKILL','Independent SKILL list and expression subset / CPython WASI']}
controls=[('x=6 printf("%d" x * 7)\n','42'),('i=9 foreach(i reverse(list(1 2 3)) printf("%d" i)) printf("%d" i)\n','3219'),('a=list(7 5 3) printf("%d/%d" car(cdr(a)) length(a))\n','5/3'),('printf("%s" strcat("ab" "cd"))\n','abcd'),(skill('a\nb"\\c%d'),'a\nb"\\c%d')]
def register(reg):
    reg('cadenceskill','python',['-B','/tools/atlas08c.py'],controls,'pldb.io/concepts/cadence-skill.html')
