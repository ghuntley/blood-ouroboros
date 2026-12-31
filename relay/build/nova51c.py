import re
def spellcast(s):
    parts=re.split('(["\r\n])',s)
    return ''.join('shout the many cries of '+('get the character from the spell '+str(ord(t)) if i%2 else '"'+t+'"')+'\n' for i,t in enumerate(parts) if t)
wrap={'spellcast':spellcast}
labels={'spellcast':['SpellCast','SpellCast block and expression interpreter / Python WASI']}
samples=[('create a new spell named x with the power of 7\nshout the many cries of duplicate the power of x 6 times','42'),('cast only if the spell is 3 less than 4 is true do\nshout the many cries of "ok"\nelse do\nshout the many cries of "no"\ndone','ok'),('shout the many cries of may the sorcerers cast their spells on "A"','65'),(spellcast('a"\nb\\c'),'a"\nb\\c')]
bad=['shout the many cries of missing','create a new spell named x','shout the many cries of "bad']
def register(reg):
    reg('spellcast','python',['-B','/tools/nova51c/spellcast.py'],samples,'esolangs.org/w/index.php?title=SpellCast&oldid=156303')
