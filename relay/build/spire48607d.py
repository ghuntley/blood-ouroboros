import json
def emit(s):
    return '1:MEMSIZE 0;2:SHOW '+json.dumps(s)+';3:END;'
wrap={'tewel07':emit}
labels={'tewel07':['TEWELSWAC','Independent label and statement subset / CPython WASI']}
negative={'tewel07':'1:GOTO lost;'}
def register(reg):
    reg('tewel07','python',['-B','/tools/spire48607d/main.py'],[
       ('1:MEMSIZE 2;2:NEW B IS 3;loop:SHOW $B;3:SET B [$B - 1];4:([$B > 0]) GOTO loop;5:END;','321'),
       ('1:MEMSIZE 4;2:NEW V IS 6;3:PRINT [$V * 7];','42\n'),(emit('hi!'),'hi!')
    ],'esolangs.org/w/index.php?title=TEWELSWAC&oldid=52994')
