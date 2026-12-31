def encode(s):
    assert '"' not in s
    return 'PRINT("'+s+'")'
wrap={'callablelang':encode}
labels={'callablelang':['Callable','Independent Callable string functions / CPython WASI']}
negative='NO-SUCH("x")'
def register(reg):
    reg('callablelang','python',['-B','/tools/nova10a/main.py'],[
        ('PRINT("Hello, world!\n")','Hello, world!\n'),
        ('PRINT(CAT(SEEK("HAYSTACK","AYS"),SUBTRACT("CAT","C")))','TACAT'),
        ('VAR-SET("n","xxx")\nWHILE-NEQ(VAR-GET("n"),"",PRINT(VAR-GET("n")),VAR-SET("n",SUBTRACT(VAR-GET("n"),"x")))','xxxxxx'),
        ('IF-EQ("1","0",PRINT("no"))\nIF-NEQ("a","b",PRINT("yes"))','yes')
    ],'esolangs.org/w/index.php?title=Callable&oldid=128893')
