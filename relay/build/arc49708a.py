import worldada
D='__INSERT_TABLE__'
def emit(t):
    return ''.join('='+str(n)+'>' for n in t.encode())
def jumper08(s):
    assert '\0' not in s
    return D.join(emit(t) for t in s.split(D))+'='
def ada(s):
    prefix='''  procedure Emit (Data : in VString) is
  begin
    for I in 1 .. Length (Data) loop
      Put ("=");
      Put (Character'Pos (Element (Data,I)), 0);
      Put (">");
    end loop;
  end Emit;
'''
    return worldada.ada(s).replace('  procedure E (',prefix+'  procedure E (').replace('Put (Chunk);','Emit (+Chunk);')
def io(s):
    a,b=worldada.io(s).split(D)
    assert b.count(r'\x50ut(')==2,repr(b[-500:])
    return a.replace(chr(39),r'\x27')+D+b.replace(chr(39),r"\x27").replace(r'\x50ut(',r'\x45mit(+')
def expand(s):return worldada.expand(s).replace('Put(','Emit(+')
def table(s):return emit(s)
wrap={'jumper08':jumper08,'io':io,'ada':ada}
labels={'jumper08':['Jumper','Somnium byte RAM interpreter / CPython WASI']}
negative={'jumper08':('<','negative pointer')}
def register(reg):
    reg('jumper08','python',['-B','/tools/arc49708a/main.py'],[
        ('=42>+10<+23>=','A'),
        ('=3>=62<>+<-?:4#=66','B'+'A'),
        ('=255+66>=66','AB'),
        ('=63?+2>?:6=66','AB'),
        (jumper08('Hi!'),'Hi!')
    ],'esolangs.org/w/index.php?title=Jumper&oldid=198565')
