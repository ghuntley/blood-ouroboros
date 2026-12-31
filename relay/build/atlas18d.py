def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '🔡' not in s
    return 'Line🟰🔡'+s[:-1]+'🔡\n🖨️Line\n'
wrap={'popaemoji':source}
labels={'popaemoji':['EmojiLang (Mihai Popa)','Mihai Popa EmojiLang / Python WASI']}
def register(reg):
    reg('popaemoji','python',['-B','/tools/atlas18d/main.py'],[
        ('6✖️7➡️product\n🖨️product\n','42\n'),
        ('x🟰2\n❓x🟰2\n🖨️x\nx➕1➡️x\n🛑❓\n🖨️x\n','2\n3\n'),
        ('x🟰4\n⁉️x🟰0\n🖨️🔡wrong🔡\n🎌⁉️x🟰4\n🖨️🔡right🔡\n🎌\n🖨️🔡wrong🔡\n','right\n'),
        ('🏁💬\n🏁💬\n💬🔚\n🖨️🔡hidden🔡\n💬🔚\n🖨️🔡visible🔡\n','visible\n'),
        (source('Hello, world!\n'),'Hello, world!\n')],'esolangs.org/w/index.php?title=EmojiLang_(Mihai_Popa)&oldid=145138')
