import subprocess

def fart(args):
  return (["echo HI"])


def OS(args):
  if len(args) != 1 or args[0] == "":
    debug("No OS specified", Level=3)
    return
  #debug(str(args), Level=3)
  if args[0] in _getMachines():
    user = os.getlogin()
    openTTY()
    time.sleep(.2)
    print("Found " + args[0])
    yield ('...')
    yield ('machinectl shell ' + user + '@' + args[0] + " /bin/bash")
    return
  else:
    debug("Cannot find '" + args[0] + "' Running machines:", Level=3)
    return (['machinectl list'])
  
#tab def must be lowercase
def tab_os(*args):
  fullRuturn = []
  for machine in _getMachines():
    fullRuturn.append("OS " + machine)
  return fullRuturn

def _getMachines():
  stdOUT = subprocess.check_output(['machinectl', 'list'])
  #debug("OUT='" + stdOUT + "'", Level=3)
  machines = []
  for line in str(stdOUT).split('\\n'):
    if "MACHINE CLASS" in line:
      continue
    if line == "":
      break
    #debug(line, Level=3)
    machines.append(line.split(" ")[0])
  return machines
