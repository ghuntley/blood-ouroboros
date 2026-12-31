import worldfun
D='__INSERT_TABLE__'
alphabet='0123456789abcdefX'
keys=['P'+v*n for n in range(1,5) for v in 'AEIOU']
names=dict(zip(alphabet,keys))
mapping={ord(c):v+' ' for c,v in names.items()}
def encode(s):
    return s.translate(mapping)
def char(c):
    return ''.join('p'+'aeiou'[(ord(c)//d)%5] for d in (125,25,5,1))
class Program(str):pass
def peepoo(s):
    # Loop over the bytes of the C++ source and emit Functoid string literals.
    src=s.target
    assert s.isascii() and src.isascii() and worldfun.functoid(src)==s
    pre=''.join(v+' pe '+char(c)+' ' for c,v in names.items())
    data=D.join(''.join(names.get(c,char(c))+' ' for c in part) for part in src.split(D))
    code=pre+'PAPA pe pepe '+data+'pepe pepo PAPE po pepepe PAPA PAPI pe PAPA pepepi PAPE '
    code+='paa '+char('"')+' paa POpi PAPI paa '+char('"')+' paa '+char(',')+' pope paapa '+char('@')+'\n'
    return Program(code)
def gzlang(s):
    if not isinstance(s,Program):return worldfun.gzlang(s)
    assert s.endswith('\n')
    pre,post=s[:-1].split(D)
    # The variable codes are uppercase and cannot be touched by later replacements.
    chain=''.join('.replaceAll("'+c+'","'+v+' ")' for c,v in names.items())
    return 'lockedIn msg = "'+D+'"'+chain+'\nspill("'+pre+'" + msg + "'+post+'")\n'
wrap={'peepoo':peepoo,'gzlang':gzlang}
labels={'peepoo':['Peepee poopoo Language','JureBevc / independent C++17 WASI interpreter']}
def register(reg):
    reg('peepoo','cometP1',[],[
      ('PA pe pipipo PE pe pipipi paa PA pupu PE','42'),
      ('poo PAAA PA poo peepee PA pupu PA poopoo paa pee PAAA pipipo pee','36'),
      ('PA pe pepe pi pipo pipi pepe pepo PE po pepepe PA pii PE paa PA pepepi PE piipii pope','23'),
      ('PA pe pepe papipupi papupape pepe PA pepepi pi pe papepopi PA pepepa papapipa pepo PE po pepepe PA paa PA pepepi PE pope','H*\n'),
      ('paapa POpi papupapa','100\n'),
      (peepoo(worldfun.functoid('A7\n')),worldfun.functoid('A7\n')),
    ],'github.com/JureBevc/peepoo/tree/f60fd24be42894bfb4fb7bae03c736e94e316ad5')
