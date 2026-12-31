def encode(s):
    assert '\r' not in s
    return '\noutnl\n'.join('outs '+x if x else '' for x in s.split('\n'))+'\n'
wrap={'tarflex':encode}
labels={'tarflex':['Tarflex','Reflective instruction list interpreter / CPython WASI']}
tests=[
 ('inc n\ninc n\ninc n\n:L\noutv n\ndec n\nif n > z goto L','321'),
 ('inc x\nmov y x\nstore z y\ndec y\nload a z\noutv a','1'),
 ('push end\nouts tail\nouts head\n:end','headtail'),
 ('if z == z goto alter\n:orig\nouts A\nouts B\n:alter\nif isempty orig goto rev\nunshift rev head orig\nshift orig\nif z == z goto alter\n:rev','BA'),
 ('inc i\npushlab a b\npush b\noutv i\n:a\nouts X','X1'),
 ('push a\ninc n\n:a\n!selfprint','push a\ninc n\n:a\n!selfprint\ninc n'),
 (encode(' space\n\nend '),' space\n\nend ')]
def register(reg):
    reg('tarflex','python',['-B','/tools/pulse28a/tarflex.py'],tests,'esolangs.org/w/index.php?title=Tarflex&oldid=140078')
bad=['goto nowhere','if x == x goto bad','inc a b']
payload='A" B\t#\n\n'
