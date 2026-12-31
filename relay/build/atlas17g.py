def cfscript(s):
    assert '\n' not in s and '\r' not in s
    return 'writeoutput("'+s.replace('"','""').replace('#','##')+'");'
labels={'cfscript':['CFScript','ColdFusion script statements / CPython WASI']}
wrap={'cfscript':cfscript}
def register(reg):
    reg('cfscript','python',['-B','/tools/atlas17g/main.py'],[
        ('unitPrice = 7; writeOutput("Total: #UNITPRICE * 6#");','Total: 42'),
        ('name="CFScript"; writeOutput(lCase(left(Name,2)) & len(name));','cf8'),
        ('amount=5; writeOutput("## #amount + 3 * 2#" & chr(10));','# 11\n'),
        (cfscript("Here's #1"),"Here's #1")
    ],'cfdocs.org/cfscript')
