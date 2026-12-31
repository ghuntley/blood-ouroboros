import re
def emit(s):
    special={'"':('A',34),'\n':('E',10),'\\':('I',92)}
    head=''.join(f'nanpa {k} sin li nanpa {n}. ' for c,(k,n) in special.items() if c in s)
    chunks=[]
    for part in re.split(r'(["\\\n])',s):
        if part:chunks.append(('nanpa '+special[part][0]+' lon nasin sitelen Juniko') if part in special else '"'+part+'"')
    return head+''.join('o toki e ni: '+text+'.' for text in chunks)
wrap={'sonjalang':emit}
labels={'sonjalang':['Sonjalang','Sonjalang typed integer and string subset / CPython WASI']}
controls=[('nanpa A sin li nanpa luka wan. nanpa A li nanpa A kulupu nanpa 7. o toki e ni: nanpa A.','42'),('nimi A sin li "ka". o toki e ni: nimi A kulupu nanpa tu.','kaka'),(emit('one "two"\n'),'one "two"\n')]
def register(reg):
    reg('sonjalang','python',['-B','/tools/pulse44b/main.py'],controls,'esolangs.org/wiki/Sonjalang')
