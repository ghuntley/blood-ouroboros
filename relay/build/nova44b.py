def emit(s):
    def literal(chunk):
        return '.'+chunk.replace('\n','\\n').replace('.','\\.')+'.' if chunk else ''
    return '"\\'.join(literal(chunk) for chunk in s.split('\\'))+'@'
wrap={'uyu':emit}
labels={'uyu':['Uyu','Ouroboros Uyu stack and loop subset / CPython WASI']}
controls=[('3[<1-]. done\\n.@','321 done\n'),('6 7*<~.\\..#A 1+<@','42.66'),('2(<1-)"!@','21!'),('4|* 3%<@','1')]
def register(reg):
    reg('uyu','python',['-B','/tools/nova44b/main.py'],controls,'esolangs.org/wiki/Uyu')
