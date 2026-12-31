import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return ('&out.WriteLine("'+s[:-1].replace('"','""')+'");\n')
wrap={'pc48':emit}
labels={'pc48':['PeopleCode','File writes, local variables and string operations subset / QuickJS']}
def register(reg):
 reg('pc48','qjs',['--std','--script','/tools/spire48648a.js'],controls,'docs.oracle.com/cd/E25688_01/pt852pbr0/eng/psbooks/tpcr/htm/tpcr21.htm')
controls=[('Local number &x = 6 * 7; &out.WriteLine(String(&x));', '42\n'), ('&out.WriteString(Upper("a")); &out.WriteLine(Substring("BCD",2,1));', 'AC\n'), ('Local string &s = "hi"; &out.WriteLine(&s | Char(33));', 'hi!\n')]
negative='&out.WriteLine(&unknown);'
