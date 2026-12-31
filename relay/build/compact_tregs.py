"""Encode runs of backslashes with T-Regs global substitutions."""
import schemenine

def tregs(s):
    # A tilde followed by a lowercase letter outside the hex/X table alphabet
    # cannot be formed in the table or straddle two adjacent markers.
    marks = ['~'+c for c in 'ghijklmnopqrstuvw' if '~'+c not in s]
    if not marks or '\\' not in s:
        return schemenine.tregs(s)
    # At most two extra rules. Expand the long runs before restoring slashes.
    used = [marks[0]]
    encoded = s.replace('\\',used[0])
    for mark in marks[1:3]:
        run = used[-1] * 8
        if encoded.count(run) < 4:
            break
        encoded = encoded.replace(run,mark)
        used.append(mark)
    code = schemenine.tregs(encoded)
    line = 20
    for i in range(len(used)-1,0,-1):
        code += f'{line} /{used[i]}/{used[i-1]*8}/g\n'
        line += 10
    return code + f'{line} /{used[0]}/' + '\\\\' + '/g\n'
