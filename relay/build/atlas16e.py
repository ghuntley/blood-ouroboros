import teamrustuzumpl
def umpl_quoted(s):
    return teamrustuzumpl.umpl(s).replace("'",r"\x27").replace('"',r'\x22')
def symbolplus(s):
    assert '"' not in s and '\n' not in s
    return '$1"'+s+'">*$'
wrap={'symbolplus':symbolplus,'umpl':umpl_quoted}
labels={'symbolplus':['Symbol+Lang','Mihai Popa / Symbol+Lang loop subset under CPython WASI']}
def register(reg):
    reg('symbolplus','python',['-B','/tools/atlas16e/symbolplus.py'],[
        ('@Hello#5 $3 ?Hello *$','555'),
        ('$2 $3 "x"> *$ "y"> *$','xxxyxxxy'),
        ('$0 "never"> *$ $3 "once"> *. "never"> *$','once'),
        ('%"note" @a#1 ?a @a#2 ?a','12'),
        (symbolplus('Hello, world!'),'Hello, world!')], 'esolangs.org/w/index.php?title=Symbol%2BLang&oldid=125316')
