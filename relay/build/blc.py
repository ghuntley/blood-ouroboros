"""Encode a closed BLC8 term returning a list of byte lists."""
from pathlib import Path
nil='000010'
true='0000110'
pair='0000000101101110110'
zero='0000010110'+true+'110'
one='0000010110'+nil+'110'
pre='00'+'01'*4+'00'*4
post='10'+pair+zero+one+nil
def program(payload):
 bits=pre+''.join('010111110'+''.join('01110' if b=='1' else '011110' for b in format(c,'08b'))+'10' for c in payload)+post
 return bytes(int((bits[i:i+8]).ljust(8,'0'),2) for i in range(0,len(bits),8))
if __name__=='__main__':
 root=Path(__file__).resolve().parent/'anchors'
 lua=(root/'lua.in').read_text().split('local buf=')[0]+"""local buf='%s'
local function push(x)
 buf=buf..x
 local j=1
 while j+7<=#buf do
  io.write(string.char(tonumber(buf:sub(j,j+7),2)))
  j=j+8
 end
 buf=buf:sub(j)
end
for i=1,#s do
 local x=s:byte(i)
 local bits='010111110'
 for k=7,0,-1 do
  bits=bits..(((x>>k)&1)==1 and '01110' or '011110')
 end
 push(bits..'10')
end
push('%s'..'0000000')
"""%(pre,post)
 blood=(root/'blood.in').read_text()
 from blocks import order,wrap,D
 *outer,anchor=order(True)[1][1].split()
 if anchor!='lua' or order(False)[1]!=order(True)[1]:raise ValueError('unexpected Lua group')
 entry=lua
 for name in reversed(outer):entry=wrap[name](entry)
 if '"#' in entry:raise ValueError('Blood raw string delimiter collision')
 p,s=entry.split(D)
 blood=blood[:blood.index('let prefix')]+'let prefix = r#"'+p+'"#\n    let suffix = r#"'+s+'"#\n'+blood[blood.index('    std.sys.Stdio.write_out'):]
 (root/'lua.in').write_text(lua)
 (root/'blood.in').write_text(blood)
