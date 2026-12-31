def encode(s):
 assert s.endswith('\n') and s.isascii()
 mapping={i:f'\\x{i:02X}' for i in [*range(32),39,92,127]}
 return "say '"+s[:-1].translate(mapping)+"'\n"
wrap={'netrexx':encode}
labels={'netrexx':['NetRexx','NetRexx procedural and string method subset / Python WASI']}
controls=[
 ("text = 'Relay'\nsay text.upper(2,2)\nsay text.reverse\n",'RELay\nyaleR\n'),
 ("x=1; loop i=1 to 5; x=x*i; end; say x\n",'120\n'),
 ("say 'a'.upper || 'bc'.reverse\nsay 'test'.length\n",'Acb\n4\n'),
 ("loop j=5 to 1 by -2\nsay j+1\nend j\n",'6\n4\n2\n'),
 (encode("Y'\\$ab\n\tz\n"),"Y'\\$ab\n\tz\n")]
def register(reg):
 reg('netrexx','python',['-B','/tools/atlas12b/netrexx.py'],controls,'netrexx.org/Tutorial/nr_6.html')
