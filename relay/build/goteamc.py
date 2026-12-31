from json import dumps as q
def miller(s):
    # The inserted table must exclude !. Miller gssub performs literal replacements.
    t = s
    replacements = []
    for i, count in enumerate((4096, 512, 64, 8)):
        marker = '!' + str(i)
        if marker in t:
            raise ValueError('Miller marker collision')
        run = '\\' * count
        if run in t:
            t = t.replace(run, marker)
            replacements.append((marker, run))
    expr = q(t)
    for marker, run in reversed(replacements):
        expr = f'gssub({expr},{q(marker)},{q(run)})'
        t = t.replace(marker, run)
    assert t == s
    return 'begin {printn ' + expr + '}'
wrap={
 'arrai':lambda s:'let x = '+q(s)+'; x',
 'miller':miller,
 'bloblang':lambda s:'root = '+q(s)
}
rows=[
 ('arrai','arrai','arr-ai/arrai','6 * 7','let x = "Yo"; x'),
 ('miller','Miller DSL','johnkerl/miller','begin {printn 6 * 7}','begin {printn "Yo"}'),
 ('bloblang','Bloblang','redpanda-data/benthos','root = 6*7','root = "Yo"')
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamc'+n,[],[(a,'42'),(b,'Yo')],'github.com/'+url)
