import json,re
def prefix(s):
    assert s.isascii()
    parts=re.split(r'(["\x00-\x1f\\])',s)
    body=''.join('print '+('toascii '+str(ord(p)) if i%2 else '"'+p+'"')+' ' for i,p in enumerate(parts) if p)
    return 'define main:\nseq '+body+'end\n'
def shorto(s):
    assert s.isascii()
    return '$'+json.dumps(s)+' 1*,;'
wrap={'prefix':prefix,'shorto':shorto}
labels={'prefix':['PREFIX','PREFIX function and control subset / CPython WASI'],'shorto':['ShortO','ShortO stack and output subset / CPython WASI']}
tests={
'prefix':[
('define main:\ndecl i set i 0 while lt i 4 seq print toascii add 65 i set i add i 1 end','ABCD'),
('dec s set s "red" con s "wood" if eq len s 7 print sstr s 4','o'),
('seq print tostring add mul 6 7 mod 19 4 print toascii fromascii "!" end','45!'),
(prefix('abc\\n\n"hi"\t'),'abc\\n\n"hi"\t')],
'shorto':[
('total=$7 6*,;!','total=42!'),
('$"test" 3*"es"-,;','tttttt'),
('$"ok"2^+, 65\', 0!,;','okokA1'),
('old$C "abc"L, "23"~2+,;','325'),
(shorto('abc\\n\n"hi"\t'),'abc\\n\n"hi"\t')]}
def register(reg):
    for key,rev in [('prefix',34548),('shorto',130154)]:
        reg(key,'python',['-B','/tools/orbit06a/'+key+'.py'],tests[key],'esolangs.org/w/index.php?title='+labels[key][0]+'&oldid='+str(rev))
