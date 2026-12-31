def encode(s):
    assert not any(c in s for c in "'\r\n")
    return "'"+s+"'p.\n.x.\n"
wrap={'between':encode}
labels={'between':['Between','infix instruction and branch subset / CPython WASI']}
controls=[("'a'v.\n[a]s|6|\n|[a]*|7||p.\n.x.\n",'42'),
          ("'x'v.\n[x]s|1|\n[x]p.\n[x]s|[x]+|1||\n|2|f(|4|>[x])\n.x.\n",'123'),
          ("|2|f.\n'bad'p.\n|'23'c.|p.\n.x.\n",'23')]
def register(reg):
    reg('between','python',['-B','/tools/orbit00c/between.py'],controls,'esolangs.org/w/index.php?title=Between&oldid=194479')
