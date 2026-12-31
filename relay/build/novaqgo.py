"""Emit Simply instructions using a Q lookup table, avoiding repeated concatenation."""
import rustqts

def qgo(item):
    framed=hasattr(item,'simply')
    s=(item.simply if framed else item).target
    alphabet=set(s+'0123456789abcdefX')
    assert s.isascii() and chr(96) not in alphabet
    # Algebrite wraps this program in double quotes. Reserve one unused
    # character as an alternate index for the instruction emitting a quote.
    if '"' in s:
        alt=next((ch for ch in '~!$%&|@?^:;{}[]#' if ch not in alphabet),None)
        if alt is None:
            alt=next(chr(i) for i in range(32,127) if chr(i) not in alphabet and i not in (92,96))
        s=s.replace('"',alt)
    else:
        alt=None
    rows=[]
    for i in range(128):
        ch=chr(i)
        if ch==alt:ch='"'
        rows.append('`chr x'+str(ord(ch))+'`+e' if ch in alphabet else '0')
    setup='print(`'+rustqts.head((item.simply if framed else item).target)+'`);e=string(10);a=['+','.join(rows)+'];s=`'+s+'`;'
    parts=','.join('a[int(s[i+'+str(i)+'])]' for i in range(64))
    loop='i=0;for i+64<=len(s) {print('+parts+');i=i+64};for i<len(s) {print(a[int(s[i])]);i++}'
    if framed:
        return 'print(`(if 1 `,string(34));'+setup+loop+';print(string(34),` `,string(34),string(34),`)\n`)'
    return setup+loop
wrap={'qgo':qgo}
labels={}
def register(reg):pass
