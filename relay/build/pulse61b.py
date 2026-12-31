import json
def main(s):return 'void main() { '+s+' }\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return main('PrintString('+json.dumps(s[:-1])+');')
wrap={'nwscript':encode}
labels={'nwscript':['NWScript','NWScript console log and string library subset / CPython WASI']}
def register(reg):
    reg('nwscript','python',['-B','/tools/pulse61b.py'],[
     (main('int n = 6; PrintString("v=" + IntToString(n*7));'),'v=42\n'),
     (main('string s = "abcdef"; PrintString(GetSubString(s, 2, 3));'),'cde\n'),
     (main('int i = 0; while(i < 3) { PrintString(IntToString(i)); i = i+1; }'),'0\n1\n2\n'),
     (encode('Hi"\\\nthere\n'),'Hi"\\\nthere\n')],'www.nwnlexicon.com/PrintString')
