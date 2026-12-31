from json import dumps
def sapphire_ghost(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert '#{' not in s
 return 'say('+dumps(s,ensure_ascii=False)+')\n'
wrap={'sapphire_ghost':sapphire_ghost}
labels={'sapphire_ghost':['Sapphire (ghost-2424)','ghost-2424/sapphire-lang']}
def register(reg):
 reg('sapphire_ghost',"teamrusthn",[],[('let x = 6\nsay("value #{x * 7}")', 'value 42\n'), ('say("Hi")', 'Hi\n'), ('say("a\\nb")', 'a\nb\n')],'github.com/ghost-2424/sapphire-lang')
