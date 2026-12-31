def emit(s):
    assert s.isascii() and '\x00' not in s
    words = ["'"+s[i:i+8192].replace("'","'\\''")+"'" for i in range(0,len(s),8192)]
    if '__INSERT_TABLE__' in s:
        # Keep a single, contiguous insertion site even on a chunk edge.
        words=["'"+s.replace("'","'\\''")+"'"]
    return "relayload=("+" ".join(words)+")\n"+'print -rn -- "${(j::)relayload}"\n'
wrap={'zsh':emit}
labels={'zsh':['Z shell','Zsh array and parameter expansion subset / CPython WASI']}
def register(reg):
    reg('zsh','python',['-B','/tools/atlas01d.py'],[
       ("v=('a' 'Bee' 'C')\n"+'print -r -- "${(j:_:U)v}"\n','A_BEE_C\n'),
       ("v=('zero' 'one' 'two')\n"+'print -rn -- "${v[1]}"\nprint -rn -- "${v[-1]}"\n','zerotwo'),
       (emit("a'$\"\n\\end"),"a'$\"\n\\end")],'zsh.sourceforge.io/Doc/Release/Expansion.html')
