def macrosia(s):
    if any(c in s for c in '[]/\\'): raise ValueError('unsupported macro argument')
    return '[repeat/[subtract/3/2]/'+s+'/]'
wrap={'macrosia':macrosia}
labels={'macrosia':['Macrosia','Independent Macrosia builtins subset / CPython WASI']}
controls=[
 ('[[if/false/add/subtract]/5/10]','-5'),
 ('[add/1/2/[multiply/3/4]]','15'),
 ('[repeat/[add/1/2]/[upper/abc]/!]','ABC!ABC!ABC'),
 ('[if/[equal/hi/hey]/x/[equal/a/a]/y/z]','y'),
 ('[assert/true][concat/x/y][]','xy'),
 (macrosia('A\nB\n'),'A\nB\n')]
def register(reg):
    reg('macrosia','python',['-B','/tools/nova04a/main.py'],controls,'esolangs.org/w/index.php?title=Macrosia&oldid=194932')
