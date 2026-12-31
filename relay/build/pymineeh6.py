def flowlangchr(s):
    assert s.endswith('\n') and '"' not in s and not any(chr(92)+c in s for c in "ntr")
    return 'print "' + s[:-1].replace(chr(92),chr(92)*2) + '"\n'
wrap={'flowlangchr':flowlangchr}
labels={'flowlangchr':['FlowLang (ChilliRoger)','ChilliRoger/flowlang']}
files={'flowlangchr':'f5run'}
samples={'flowlangchr':[('let x = 6\nprint x * 7','42\n'), ('print 50 - 14','36\n')]}
def register(reg):
    for id, (label, repo) in labels.items():
        reg(id, 'python', ['-B','/tools/pymineeh6/'+files[id]+'.py'], samples[id], 'github.com/'+repo)

def spel_line(s):
    import teamjsmulti
    return teamjsmulti.spel(s) + '\n'

def tamte_code(s):
    from goteamex import tamte
    return tamte(s).replace('"',r'\x22')
def minko_code(s):
    from goteamex import minko
    return minko(s).replace(chr(92),chr(34)+chr(36)+"O'92'O"+chr(34))
