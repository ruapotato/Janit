#yield ... to enter shell after
def ssh(name):
  if name in janit.importedSSH.keys():
    cmd = "ssh " + janit.importedSSH[name][0] + "@" + janit.importedSSH[name][1] + " -p " + janit.importedSSH[name][2]
    yield cmd
    yield "..."
  
def tabSSH():
  canReturn = []
  for name in janit.importedSSH.keys():
    canReturn.append(name)
  return canReturn
  
