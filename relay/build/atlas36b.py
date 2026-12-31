def encode(s):
 assert '\r' not in s and '\x00' not in s
 return 'printn\n'.join(('pushs '+x+'\nprints\n') if x else '' for x in s.split('\n'))
wrap={'multistacker':encode}
labels={'multistacker':['MultiStacker','Local four-stack evaluator / QuickJS']}
controls=[
 ('pushi 7\npushi 6\npushs x\nopi\nif_printi\n','42'),
 ('pushs stacks\npushs four\npushi 2\nmerge\nprints','four stacks'),
 ('pushi 2\npushi 5\npushs >\nopi\npopb\npushs yes\nif_prints\n','yes'),
 ('pushi 3\nfor_pushs hi\npushi 3\nfor_prints\n','hihihi'),
 ('pushf 1.5\nclonef\npushs +\nopf\nftoi\nprinti','3'),
 ('pushi 5\npushi 8\npushs -\nopi\nprinti','3'),
 ('pushs A\npushs B\nflips\nprints\nprints\nprintn','AB\n'),
 (encode('hello  \n\n  world\n'),'hello  \n\n  world\n')]
def register(reg):
 reg('multistacker','qjs',['--std','--script','/tools/atlas36b.js'],controls,'esolangs.org/w/index.php?title=MultiStacker&oldid=134338')
