import subprocess

def _service(args, action="disable"):
  if len(args) != 1 or args[0] == "":
    janit.debug(action + " OS", Level=3)
    return
  if args[0] in _getMachines() or action=="start" or action=="enable":
    systemctlStr = "systemctl " + action + " systemd-nspawn@"+ args[0] +".service"
    yield (systemctlStr)


def disable(args):
  return _service(args)

def enable(args):
  return _service(args, action="enable")

def start(args):
  return _service(args, action="start")

def stop(args):
  return _service(args, action="stop")

def OS(args):
  if len(args) != 1 or args[0] == "":
    janit.debug("No OS specified", Level=3)
    return
  #janit.debug(str(args), Level=3)
  if args[0] in _getMachines():
    user = janit.os.getlogin()
    janit.openTTY()
    janit.time.sleep(.2)
    print("Found " + args[0])
    yield ('...')
    yield ('machinectl shell ' + user + '@' + args[0] + " /bin/bash")
    return
  else:
    janit.debug("Cannot find '" + args[0] + "' Running machines:", Level=3)
    return (['machinectl list'])


#tab def must be lowercase
def tab_os(*args):
  fullRuturn = []
  for machine in _getMachines():
    fullRuturn.append("OS " + "KDKD" +machine)
  return fullRuturn

#same tabbing as tab_os
def tab_disable(*args):
  fullRuturn = []
  for machine in _getMachines():
    fullRuturn.append("disable " + machine)
  return fullRuturn

def tab_enable(*args):
  fullRuturn = []
  for machine in ['ubuntu','arch']:
    fullRuturn.append("enable " + machine)
  return fullRuturn

def tab_start(*args):
  fullRuturn = []
  for machine in ['ubuntu','arch']:
    fullRuturn.append("start " + machine)
  return fullRuturn

def tab_stop(*args):
  fullRuturn = []
  for machine in _getMachines():
    fullRuturn.append("stop " + machine)
  return fullRuturn



def _getMachines():
  stdOUT = subprocess.check_output(['machinectl', 'list'])
  #janit.debug("OUT='" + stdOUT + "'", Level=3)
  machines = []
  for line in str(stdOUT).split('\\n'):
    if "MACHINE CLASS" in line:
      continue
    if line == "":
      break
    #janit.debug(line, Level=3)
    machines.append(line.split(" ")[0])
  return machines


