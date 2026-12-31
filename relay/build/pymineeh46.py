import json
def buzzfizz(s):
    return 'print '+json.dumps(s,ensure_ascii=False)+'\n'
wrap={'buzzfizz':buzzfizz}
labels={'buzzfizz':['BuzzFizz','Independent BuzzFizz counter machine']}
files={'buzzfizz':'run'}
samples={'buzzfizz':[('$a++\nif 2\\$a: print "E"\nelse: print $a\nif 4\\$a: # done\nelse: loop\n','1E3E'),('$x++\n$x++\nif $x\\8: print 42\nelse: print 0\n','42'),('print "a\\nb\\x21"\n','a\nb!')]}
def register(reg):
    reg('buzzfizz','python',['-B','/tools/pymineeh46/run.py'],samples['buzzfizz'],'esolangs.org/w/index.php?title=BuzzFizz&oldid=137844')
