import json
def say(v):return 'I AM GOING TO SAY '+v+' BECAUSE I CAN\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return 'LETS MAKE A VARIABLE NAMED Text WITH THE VALUE OF '+json.dumps(s[:-1])+'\n'+say('Text')
wrap={'waidwmy':encode}
labels={'waidwmy':['WaidWmy','WaidWmy selection, labels and arithmetic / CPython WASI']}
def register(reg):
    reg('waidwmy','python',['-B','/tools/pulse61c.py'],[
     ('LETS MAKE A VARIABLE NAMED N WITH THE VALUE OF 6\nLETS SELECT THE VARIABLE CALLED N\nCAN WE MULTIPLY 7 TO THE SELECTED VARIABLE\n'+say('N'),'42\n'),
     ('LETS MAKE A VARIABLE NAMED Name WITH THE VALUE OF "B"\nLETS SELECT THE VARIABLE CALLED Name\nJOIN "A" BEFORE THE SELECTED VARIABLES VALUE\nJOIN "C" AFTER THE SELECTED VARIABLES VALUE\n'+say('Name'),'ABC\n'),
     ('LETS MAKE A VARIABLE NAMED K WITH THE VALUE OF 0\nLETS SELECT THE VARIABLE CALLED K\nMAY I TALK ABOUT LOOP HERE\nCAN WE ADD 1 TO THE SELECTED VARIABLE\nIF K IS LESS THAN 5 THEN LETS TALK ABOUT LOOP\n'+say('K'),'5\n'),
     (encode('Hi"\\\nthere\n'),'Hi"\\\nthere\n')],'esolangs.org/w/index.php?title=WaidWmy&oldid=152302')
