"""Add dense vector operations to BQN.js compiler primitive bindings."""
import hashlib
from pathlib import Path

def optimize(source):
    original='88d6d3934a27ca8d6b002dd4cb9429f08cf1b28f15eb2db9308c6f9ac6e12483'
    if hashlib.sha256(source).hexdigest()!=original:
        raise ValueError('Review the BQN upstream version and wrapper before patching')
    text=source.decode()
    start=text.index('let compgen_raw = run(')
    end=text.index('\n);', start)
    patch=Path(__file__).with_name('bqn_vectors.js').read_text()
    return (text[:start]+patch+text[start:end].replace('runtime[','compilerPrimitives[')+text[end:]).encode()

if __name__=='__main__':
    import sys
    p=Path(sys.argv[1])
    p.write_bytes(optimize(p.read_bytes()))
