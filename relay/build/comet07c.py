import json
def lobby(body):return 'LOBBY TASK\n'+body+'\nVOTE 0 SUSSYBAKA\nCOMPLETED\n'
def uponthem(s):
    return lobby('ACCUSE '+json.dumps(s,ensure_ascii=False)+' SUSSYBAKA')
wrap={'uponthem':uponthem}
labels={'uponthem':['UponThem','UponThem control and variable implementation / Python WASI']}
negative={'uponthem':lobby('ACCUSE 42')}
def register(reg):
    reg('uponthem','python',['-B','/tools/comet07c/main.py'],[
        (lobby('PLAYER(red,3) SUSSYBAKA OXYGEN OPEN_DOOR red BIG_BRAIN 0 CLOSE_DOOR WHO ACCUSE red SUSSYBAKA SUSSY(red) SUSSYBAKA MELTDOWN SUSSYBAKA WHERE ACCUSE MELTDONW_TIMER SUSSYBAKA'),'3213'),
        (lobby('PLAYER(cyan,32) SUSSYBAKA VENTED(cyan) SUSSYBAKA BECAUSE OPEN_DOOR cyan IMPOSTER 42 CLOSE_DOOR ACCUSE 0 SUSSYBAKA UNLESS ACCUSE cyan SUSSYBAKA IGNORE SUSSYBAKA'),'42\n'),
        (uponthem('A\n"\\'),'A\n"\\')
    ],'esolangs.org/w/index.php?title=UponThem&oldid=100409')
