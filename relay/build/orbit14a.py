def parenthesys(s):
    text=s.translate({ord(c):'\\'+c for c in r'()[]{}<>|$\ '[:-1]})
    return '[<'+text+'>|packet]([packet])'
wrap={'parenthesys':parenthesys}
labels={'parenthesys':['Parenthesys','TBPO / independent Python interpreter']}
def register(reg):
    reg('parenthesys','python',['-B','/tools/orbit14a/main.py'],[
        ('([+|35|7])','42'),
        ('[3|a]{[a]|([a])[[-|[a]|1]|a]}(done)','321done'),
        ('[f|x|y|[*|[x]|[y]]]([f|6|7])','42'),
        ('([ind|2|abcd])([chr|65|])([len|hello|])','cA5'),
        (parenthesys('x[y]$\\\n<>|{}'), 'x[y]$\\\n<>|{}')
    ],'esolangs.org/w/index.php?title=Parenthesys&oldid=198053')
