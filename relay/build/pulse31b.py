def encode(s):
 assert s.isascii() and s.endswith('\n')
 t=s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\r',36:'\\$'})
 return 'uses "console";Console.println("'+t+'");\n'
wrap={'ferite':encode}
labels={'ferite':['Ferite','Ferite console and scalar subset / CPython WASI']}
def register(reg):
 reg('ferite','python',['-B','/tools/pulse31b/ferite.py'],[
 ('uses "console"; number x=6; number y=7; Console.println("answer="+x*y);','answer=42\n'),
 ('uses "console"; string n="world"; Console.println("hello $n");','hello world\n'),
 ('uses "console"; number i=3; while(i>0){ Console.println("$i"); i=i-1; }','3\n2\n1\n'),
 ('uses "console"; string s="abcdef"; Console.println(s[2]);','c\n'),
 (encode('a\\b "$x"\n'),'a\\b "$x"\n')],
 'ferite.sourceforge.net/files/manual.pdf')
