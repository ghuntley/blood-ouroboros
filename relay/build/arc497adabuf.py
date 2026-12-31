"""Keep the original HAC declarations and change only the WASI stdout adapter."""
import worldada
wrap = {}
labels = {}

def register(reg):
    def buffered(name, vm, args, tests, ref):
        assert (name, vm) == ('ada', 'worldada')
        reg(name, 'arc497adabuf', args, tests, ref)
    worldada.register(buffered)
