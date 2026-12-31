def unit(stmt,decl=''):
 return 'use std.textio.all; entity tb is end tb; architecture sim of tb is begin process variable l : line; '+decl+' begin '+stmt+' wait; end process; end sim;\n'
def vhdl(s):
 assert s.endswith('\n') and s.isascii() and all(c=='\n' or ' '<=c<='~' for c in s)
 return unit(' '.join('write(l, string\'(\x22'+x.replace('"','""')+'\x22)); writeline(output,l);' for x in s[:-1].split('\n')))
wrap={'vhdl':vhdl}
labels={'vhdl':['VHDL','VHDL sequential TEXTIO testbench subset / CPython WASI']}
tests=[
 (unit('for i in 1 to 6 loop a := a + 2*i; end loop; write(l,a); writeline(output,l);','variable a: integer := 0;'),'42\n'),
 (unit('for i in 3 downto 1 loop if i mod 2 = 1 then write(l,i); else write(l,string\'(" and ")); end if; end loop; writeline(output,l);'),'3 and 1\n'),
 (unit('write(l, string\'("test" & "bench")); writeline(output,l); write(l,7*4-2); writeline(output,l);'),'testbench\n26\n'),
 (vhdl('a"b\\c\n\nX\n'),'a"b\\c\n\nX\n')]
def register(reg):
 reg('vhdl','python',['-B','/tools/atlas09b/sim.py'],tests,'hdlworks.com/hdl_corner/vhdl_ref/VHDLContents/TEXTIOPackage.htm')
