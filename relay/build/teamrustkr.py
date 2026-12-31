import re
def sack(s):
    assert s.endswith('\n')
    parts=[('string(byte('+str(ord(t))+'))' if len(t)==1 and t in "\"'" else "'"+t+"'") for t in re.split("([\"'])",s[:-1]) if t]
    while len(parts)>1:
        parts=['('+parts[i]+'+'+parts[i+1]+')' if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
    return 'print('+(parts[0] if parts else "''")+');\n'
wrap={'sack':sack}
labels={'sack':['Sack','Bigjango13/Burlap']}
def register(reg):
    reg('sack','teamrustkr',[],[
        ('if 6 > 4 { print(6 * 7); }','42\n'),
        ("print('a'+string(byte(34))+'b');",'a"b\n'),
        (sack('foo\nbar\n'),'foo\nbar\n')
    ],'github.com/Bigjango13/Burlap')
