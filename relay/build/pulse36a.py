import re

def taml(s):
    assert s.isascii()
    escape={n:'/%03o'%n for n in [*range(32),34,35,47,124,127]}
    return '[Entrance]\n<var scene is "'+s.translate(escape)+'">$scene'

def kava(s):
    assert '|' not in s
    return 'Kava.function main;\n(print|'+s+'|:)\n'

def bcx(s):
    return ''.join('PRINT '+('CHR$('+str(ord(v))+')' if v in '"\n' else '"'+v+'"')+';\n' for v in re.split('(["\n])',s) if v)

def plb(s):
    lines=s.split('\n')
    def emit(line):
        return '        DISPLAY "'+line.replace('#','##').replace('"','#"')+'"'
    return ''.join(emit(line)+'\n' for line in lines[:-1])+(emit(lines[-1])+';\n' if lines[-1] else '')+'        STOP\n'

wrap={'taml':taml,'kava':kava,'bcx':bcx,'plb':plb}
labels={'taml':['TAML','Text Adventure Markup Language event subset / CPython WASI'],
        'kava':['Kava','Kava nullary function and tail-call subset / CPython WASI'],
        'bcx':['BCX','BCX string and console subset / CPython WASI'],
        'plb':['PL/B','PL/B character processing subset / CPython WASI']}
controls={
'taml':[('[Start]\n<expr (2 + 3 * 4) -> answer>$answer','14'),
        ('[A]\n<var first is "North"><expr ($first + "wind") -> title>$title\n{} B\n[B]\n$first','NorthwindNorth'),
        ('[A]\n<var n is 7><expr (%($n) + 5) -> x>$x','12')],
'kava':[('Kava.function one;\n(print|1|:)\nKava.function main;\n(print|A|;f[one||:])','A1'),
        ('Kava.function main;\n(print|x|;f[next||:])\nKava.function next;\n(print|y|;f[last||:])\nKava.function last;\n(print|z|:)','xyz'),
        ('Kava.function main;\n(print|Hello, world!|:)','Hello, world!')],
'bcx':[('DIM a$\na$ = "North"\nPRINT UCASE$(LEFT$(a$,3));\nPRINT CHR$(33,33)','NOR!!\n'),
       ('PRINT JOIN$(3,"a",CHR$(58),LCASE$("TEST"));','a:test'),
       ('PRINT RIGHT$("alpha",3)','pha\n')],
'plb':[('A INIT "red;green;blue"\nX DIM 10\nY DIM 10\nZ DIM 10\n        EXPLODE A,";",X,Y,Z\n        DISPLAY Z,",",Y,",",X;\n        STOP','blue,green,red'),
       ('TEXT DIM 12\n        MOVE "A##B" TO TEXT\n        DISPLAY TEXT,TEXT\n        STOP','A#BA#B\n'),
       ('N INIT "one"\n        DISPLAY N;\n        DISPLAY "two"\n        STOP','onetwo\n')]}
negative={'taml':'[A]\n<ask Missing>','kava':'Kava.function one;\n(print|x|:)','bcx':'PRINT MISSING$','plb':'        DISPLAY MISSING\n        STOP'}
refs={'taml':'esolangs.org/w/index.php?title=TAML&oldid=109668','kava':'esolangs.org/w/index.php?title=Kava&oldid=168297','bcx':'www.bcxbasiccoders.com/webhelp/html/printstatement.htm','plb':'www.sunbelt-plb.ca/help/htm/plb/display.htm'}
def register(reg):
    for k in wrap:
        reg(k,'python',['-B','/tools/pulse36a/'+k+'.py'],controls[k],refs[k])
