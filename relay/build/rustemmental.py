from collections import Counter

def emmental(s):
    left,right=s.encode().split(b'__INSERT_TABLE__')
    alphabet=b'0123456789abcdefX'
    aliases='ABCDEFGHIJ'
    # Save the original digit operations before rebinding the table alphabet.
    src=''.join(';#%d#%d!'%(48+i,ord(a)) for i,a in enumerate(aliases))
    def push(n):
        return '#'+''.join(aliases[int(d)] for d in str(n))
    def define(ch,n):
        body=push(n)+'.'
        return ';'+''.join(push(ord(op)) for op in body)+push(ch)+'!'
    mapping={n:chr(n) for n in alphabet}
    for n in alphabet:src+=define(n,n)
    extras=iter(b'KLMNOPQRSTUVWYZghijklmnopqrstuwxyz')
    for n,count in Counter(left+right).most_common():
        if n in mapping:continue
        ch=next(extras,None)
        if ch is None or count<10:break
        src+=define(ch,n)
        mapping[n]=chr(ch)
    def encode(b):
        return ''.join(mapping[n] if n in mapping else push(n)+'.' for n in b)
    return src+encode(left)+'__INSERT_TABLE__'+encode(right)+'\n'

wrap={'emmental':emmental}
labels={'emmental':['Emmental','Ouroboros Rust (Emmental specification)']}
def register(reg):
    reg('emmental','rustemmental',[],[
        ('#30#35+.#70#4-.','AB'),
        ('#65^#66^vv....','BABA'),
        (';#43#38!;#45#43!#60#5&.#70#4#43?.','AB'),
        (';#58#126#63#36!;#46#36#!;#0#1!;#0#2!;#0#3!;#0#4!;#0#5!;#0#6!;#0#7!#0#33#111#108#108#101#72$','Hello!'),
    ],'github.com/catseye/Emmental/tree/826516b5741d02e99d53c1e77f6c1cd165c97768')
