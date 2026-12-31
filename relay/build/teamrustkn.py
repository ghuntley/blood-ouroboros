def poline(s):
    assert s.endswith('\n') and '"' not in s
    return 'fn main() { print "' + s[:-1] + '"; }\n'
wrap={'poline':poline}
labels={'poline':['Poline','cronokirby/poline']}
def register(reg):
    reg('poline','teamrustkn',[],[
        ('fn show() { recv m; print m; }\nfn main() { spawn show() as p; send "works" to p; }','works\n'),
        ('fn twice(a) { print a; print a; }\nfn main() { twice("moon"); }','moon\nmoon\n'),
        (poline("a\nb\\c\n"),"a\nb\\c\n")
    ],'github.com/cronokirby/poline')
