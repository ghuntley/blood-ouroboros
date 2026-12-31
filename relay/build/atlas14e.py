import json
import minebraille
def incant(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return 'specialty spell named Program\n1. cast Greeting\n\nspell named Greeting\n1. say "'+s[:-1]+'"\n'
def eztarget(s):
    assert s.endswith('\n')
    return minebraille.eztarget(json.dumps(s[:-1],ensure_ascii=False)[1:-1]+'\n')
wrap={'incant':incant,'ezhil':eztarget}
labels={'incant':['Incant','Proxxa / independent Python interpreter']}
def register(reg):
    reg('incant','python',['-B','/tools/atlas14e/main.py'],[
        ('specialty spell named Program\n1. cast Greeting\n\nspell named Greeting\n1. say "Hello"','Hello\n'),
        ('spell named Never\n1. say "hidden"\nspell named Eye Of Newt\n1. say "called"\nspecialty spell named Program\n1. cast Eye Of Newt\n2. say "back"\n3. cast Eye Of Newt','called\nback\ncalled\n'),
        ('specialty spell named A\n1. cast B\n2. say "A"\nspell named B\n1. cast C\n2. say "B"\nspell named C\n1. say "C"','C\nB\nA\n'),
        (incant("a'b\n"),"a'b\n")
    ],'esolangs.org/w/index.php?title=Incant&oldid=124570')
