def encode(s):
 assert s.isascii() and '\0' not in s
 body=s.translate({n:'\\0%03o'%n for n in [*range(32),36,39,92,127]})
 return "PAYLOAD = '"+body+"'\nRESULT = \"${PAYLOAD}\"\ndo_build() {\n    printf '%b' '${RESULT}'\n}\n"
wrap={'bitbake':encode}
labels={'bitbake':['BitBake','BitBake recipe expansion with restricted printf task / CPython WASI']}
def register(reg):
 def recipe(s):return s+"\ndo_build() {\n    printf '%s\\n' '${OUT}'\n}\n"
 reg('bitbake','python',['-B','/tools/pulse31d/bb.py'],[
 (recipe('A = "old"\nOUT = "${A}"\nA = "new"'),'new\n'),
 (recipe('A = "old"\nOUT := "${A}"\nA = "new"'),'old\n'),
 (recipe('OUT ?= "b"\nOUT ?= "z"\nOUT =+ "a"\nOUT += "c"'),'a b c\n'),
 (recipe('OUT = "2"\nOUT =. "1"\nOUT .= "3"'),'123\n'),
 (encode("hi!'\\\n"),"hi!'\\\n")],
 'docs.yoctoproject.org/bitbake/bitbake-user-manual/bitbake-user-manual-metadata.html')
