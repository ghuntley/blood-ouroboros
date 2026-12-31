"""Freestajlo stack language."""
def encode(s):
    return '34.'.join('"'+t+'"@{.}#' for t in s.split('"'))+'\n'
wrap={'freestajlo':encode}
labels={'freestajlo':['Freestajlo','Independent multi-stack interpreter / CPython WASI']}
controls=[("f{$*}6f6+:",'42'),("3@{$:1-}",'321'),("7)2!6(*:",'42'),("8 3<?{'Y.}{'N.}",'Y'),("65 66 1&...",'ABA'),(encode('a"b\nc\\d\n'),'a"b\nc\\d\n')]
def register(reg):
    reg('freestajlo','python',['-B','/tools/atlas26d/freestajlo.py'],controls,'esolangs.org/wiki/Freestajlo')
