#yield ... to enter shell after
def ssh(name):
    if name in janit.imported_ssh.keys():
        cmd = "ssh " + janit.imported_ssh[name][0] + "@" + janit.imported_ssh[name][1] + " -p " + janit.imported_ssh[name][2]
        yield cmd
        yield "..."

def tab_ssh():
    can_return = []
    for name in janit.imported_ssh.keys():
        can_return.append(name)
    return can_return
