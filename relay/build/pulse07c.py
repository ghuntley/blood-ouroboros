import re
def helloabc(s):
    chunks=[]
    for part in re.split('(["\n])',s):
        if not part:continue
        if part in ('"','\n'):
            chunks.append('Ü 1\n'+'+'*ord(part)+'.')
        else:chunks.append('ß "'+part+'"')
    return 'Ä\n'+'\n'.join(chunks)+'\nÖ\n'
wrap={'helloabc':helloabc}
labels={'helloabc':['HelloWorld-Cat-A+B-Quine-SelfInterpreter-99BottlesOfBeer','Independent multilingual command and tape interpreter']}
negative={'helloabc':'Ä\nÜ 1\n[++\nÖ'}
def register(reg):
    reg('helloabc','python',['-B','/tools/pulse07c/main.py'],[
      ('Ä\nÜ 1\n++++++[>+++++++<-]>.\nÖ','*'),
      ('ㅍ\n에"Hi "에"there!"에\n큐','Hi there!'),
      ('ঠ\nক 4\n.\n.\nÄ\nß "OK"\nÖ','OK'),
      ('*:**:*** *::**:*:','He'),
      (helloabc('A"\nB'),'A"\nB')
    ],'esolangs.org/w/index.php?title=HelloWorld-Cat-A%2BB-Quine-SelfInterpreter-99BottlesOfBeer&oldid=205527')
