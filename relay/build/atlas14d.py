def gotopp(s):
    t=s.replace(';',';;').replace('»',';»').replace('\n',';n').replace('\r',';r')
    return 'GOTOPASMALIN %1\n§1\nTexte=«'+t+'»\nGOTOPRINTDUTEXTE() &Texte\nGOTOFIN\n'
wrap={'gotopp':gotopp}
labels={'gotopp':['GOTO++','GOTO++ label and text subset / independent Python interpreter']}
def register(reg):
    reg('gotopp','python',['-B','/tools/atlas14d/main.py'],[
        ('GOTOPRINTDUTEXTE() «1»\nGOTOPASMALIN %2\n§1\nGOTOPRINTDUTEXTE() «3»\nGOTOFIN\n§2\nGOTOPRINTDUTEXTE() «2»\nGOTOPASMALIN %1','123'),
        ("GOTOPRINTDUTEXTE() *`c' *`b' *`a'",'abc'),
        ('J=*(42)\nL=&J\nJ=*(8)\nGOTOPRINTDUTEXTE() &L « Answer » &J','8 Answer 42'),
        ('GOTO comment\nGOTOPRINTDUTEXTE() ; «text»','text\n'),
        (gotopp('x;»a\n«α»\n'),'x;»a\n«α»\n')
    ],'esolangs.org/w/index.php?title=GOTO%2B%2B&oldid=47290')
