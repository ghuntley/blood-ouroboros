import re
def gibberish(s):
    assert s.isascii()
    pieces=['e']
    for p in re.findall(r'[\[\]]|[^\[\]]+',s):
        if p in ('[',']'):pieces.append('['+str(ord(p))+']igteq')
        else:pieces.append('['+p+']q')
    return ''.join(pieces)+'\n'
wrap={'gibberish':gibberish}
labels={'gibberish':['Gibberish (programming language)','Three instruction sets and stack interpreter / CPython WASI']}
tests=[
 ('e67mo','42\n'),
 ('e[gibberish]37ho','beri\n'),
 ('e[ABC]1gceo','66\n'),
 ('e[hello[]bye]q 3xj eq','hello[]bye3'),
 ('[e67mq]fc','42'),
 ('e1[e1q0]gw','1'),
 (gibberish('a]b[c[[d\\\ne"'),'a]b[c[[d\\\ne"')]
def register(reg):
    reg('gibberish','python',['-B','/tools/comet59b/gib.py'],tests,'esolangs.org/w/index.php?title=Gibberish_(programming_language)&oldid=203644')
