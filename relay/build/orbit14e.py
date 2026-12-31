from orbit14d import xpml_ascii
def compactxml(s):
    tag,content=xpml_ascii(s).split('literal=',1)
    return tag+'literal='+content.replace(' ','&#32;').replace('\\','&#92;')
def fuckjp(s):
    assert s.endswith('\n') and s[:-1].split(' ')==s.split() and len(s.split())==2
    a,b=s.split()
    return f'fuck x fuck y fucking x {a} fucking y {b} fucked x y unfucked x\n'
wrap={'fuckjp':fuckjp,'xpml17':compactxml}
labels={'fuckjp':['Fuck','Josef N Patoprsty / independent Python interpreter']}
def register(reg):
    reg('fuckjp','python',['-B','/tools/orbit14e/main.py'],[
        ('fuck x fuck y fucking x 39 fucking y 3 fucked x y unfucked x','42\n'),
        ('fuck x fuck t add some noise fucking x 3 fucking t -1 motherfuck again unfucked x fucked x t motherfucked x again','321\n'),
        ('fuck x motherfucking ok fucking x skipped motherfuck ok fucking x done unfucked x','done\n'),
        (fuckjp('Hello World!\n'),'Hello World!\n')
    ],'github.com/josefnpat/fuck/tree/322000b9d5cabf036fbaf98f1340042a9ca1208a')
