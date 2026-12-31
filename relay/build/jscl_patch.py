"""JSCL 0.9.0-alpha.0 linear string stream reading and JavaScript escaping."""
from pathlib import Path
import hashlib

ORIGINAL='926fe240642e834b69889d3ee7b8ded905799fd0de837dafdec2472196c4fb33'

def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError('Expected one JSCL fragment: '+a[:60])
    return s.replace(a,b)

# v8448 is the source character vector and v8451 is its code-point cursor.
# A failed speculative read leaves the cursor in place for normal error handling.
STREAM=r'''
; if (Array.isArray(v8448) && v8448.stringp===1) {
  const standard=v8452["READ-CHAR-FN1"];
  jsclStringReaders.set(v8452, function(){
    if (v8452["READ-CHAR-FN1"]!==standard) return;
    const end=typeof v8448.fillpointer==="number" ? v8448.fillpointer : v8448.length;
    let chars=[];
    for (let i=v8451; i<end; ++i) {
      let ch=v8448[i];
      if (ch==='"') {
        v8451=i+1;
        chars.stringp=1;
        return chars;
      }
      if (ch==="\\") {
        if (++i===end) return;
        ch=v8448[i];
      }
      if (typeof ch!=="string") return;
      chars.push(ch);
    }
  });
}
return v8452;
'''
READ='''
const fastReader=jsclStringReaders.get(v9001);
if (fastReader) {
  const chars=fastReader();
  if (chars!==undefined) return chars;
}
'''
# Preserve JSCL's delimiter choice and its three substitutions, including LF.
ESCAPE=r'''
if (Array.isArray(v9461) && v9461.stringp===1) {
  const end=typeof v9461.fillpointer==="number" ? v9461.fillpointer : v9461.length;
  let single=false, dual=false;
  for(let i=0;i<end;i++) {
    if (v9461[i]==="'") single=true;
    if (v9461[i]==='"') dual=true;
  }
  const quote=single && !dual?'"':"'";
  const chars=[quote];
  for(let i=0;i<end;i++) {
    const ch=v9461[i];
    if (ch===quote || ch==="\\") chars.push("\\");
    if (ch==="\n") chars.push("\\","n");
    else chars.push(ch);
  }
  chars.push(quote);
  chars.stringp=1;
  return chars;
}
'''
# A string result built by JSCL CONCATENATE has both a string marker and
# an active fill pointer. Preserve that distinction from literal strings.
CONCAT='''
if (v5343===internals.intern("STRING")) {
  let plain=true;
  for (let i=2;i<arguments.length;i++) {
    const s=arguments[i];
    if (!Array.isArray(s) || s.stringp!==1) { plain=false; break; }
  }
  if (plain) {
    const result=[];
    for (let i=2;i<arguments.length;i++) {
      const s=arguments[i];
      const end=typeof s.fillpointer==="number" ? s.fillpointer : s.length;
      for(let j=0;j<end;j++) result.push(s[j]);
    }
    result.stringp=1;
    result.fillpointer=result.length;
    return result;
  }
}
'''

def optimize(data):
    if hashlib.sha256(data).hexdigest()!=ORIGINAL:
        raise ValueError('Review JSCL compiler output before applying this version-specific optimization')
    s=data.decode()
    s=once(s,'return v8452=l2268.fvalue(','v8452=l2268.fvalue(')
    s=once(s,'l2273.value,l2312)})','l2273.value,l2312)'+STREAM+'})')
    s=once(s,'var l2311=internals.intern(', 'const jsclStringReaders=new WeakMap();var l2311=internals.intern(')
    s=once(s,'var v9002=this;',READ+'var v9002=this;')
    s=once(s,'var v9462=this;',ESCAPE+'var v9462=this;')
    s=once(s,'var v5342=l3.value;',CONCAT+'var v5342=l3.value;')
    return s.encode()

if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    path.write_bytes(optimize(path.read_bytes()))
