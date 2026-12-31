"""FakeASM output, using WCA for literal delimiters and controls."""
import re
def encode(s):
 assert s.isascii()
 chunks=re.split(r'(["\x00-\x1f\x7f])',s)
 return ''.join(('LAC %d\nWCA\n'%ord(t) if i%2 else 'PRINT "'+t+'"\n') for i,t in enumerate(chunks) if t)+'STP\n'
wrap={'fakeasm':encode}
labels={'fakeasm':['FakeASM','Local FakeASM register and control-flow interpreter / Python WASI']}
controls=[
 ('LAC 40h\nCLC\nACC 1\nWCA\nSTP\n','A'),
 ('LXC 4\nLoop:\nWDX\nDEC X\nCXC 0\nJCS Loop:\nSTP\n','4321'),
 ('LAC 01000001b\nTAB\nLAC 2\nPHB\nPLA\nWCA\nWDA\n','A65'),
 ('LAC 67\nJSR Emit:\nSTP\nEmit:\nWCA\nRET\n','C'),
 ('LAC 65\nSTA.w 120h\nLAC 0\nLDA.w 120h\nWCA\nXRC 3\nWCA\n','AB'),
 (encode('a"b\\c\nnext'),'a"b\\c\nnext')]
def register(reg):reg('fakeasm','python',['-B','/tools/atlas39a/asm.py'],controls,'esolangs.org/w/index.php?title=FakeASM&oldid=194094')
