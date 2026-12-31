def encode(s):
    assert s.isascii() and s.endswith('\n') and '\n' not in s[:-1] and '\x60' not in s and '$(' not in s and '$'+'{' not in s
    return 'bundle agent main { reports: \x60'+s[:-1]+'\x60; }\n'
wrap={'cfeng19':encode}
labels={'cfeng19':['CFEngine','Agent policy vars and reports interpreter / CPython WASI']}
controls=[
 ('bundle agent main { vars: "v" string => "World"; "msg" string => concat("Hello ", "$(v)"); reports: "$(msg)"; }','Hello World\n'),
 ('bundle agent main { vars: "g" string => string_upcase("cat"); reports: "value=$(g)"; }','value=CAT\n'),
 ('bundle agent main { vars: "n" int => string_length("abcdef"); reports: "$(n) letters"; }','6 letters\n'),
 (encode('text "sample"\n'),'text "sample"\n')]
reject='bundle agent main { vars: "broken" string "oops"; }'
def register(reg):reg('cfeng19','python',['-B','/tools/comet19a/cf.py'],controls,'docs.cfengine.com/docs/3.28/reference/language-concepts/variables/')
