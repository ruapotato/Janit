#yield ... to enter shell after
def ssh(name):
  global importedSSH
  if name in importedSSH.keys():
    cmd = "ssh " + importedSSH[name][0] + "@" + importedSSH[name][1] + " -p " + importedSSH[name][2]
    yield cmd
    yield "..."
  
def tabSSH():
  canReturn = []
  for name in importedSSH.keys():
    canReturn.append(name)
  return canReturn
  
