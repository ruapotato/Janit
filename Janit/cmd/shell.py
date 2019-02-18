#!/usr/bin/python3


#############################################
####################LIST#####################
#############################################
def List(args):
  fullCMD = " ".join(args)

  #janit.print(fullCMD)
  if fullCMD == "users active":
    yield('who')
  elif fullCMD == "users":
    yield("...")
    yield('cut -d: -f1 /etc/passwd | less')
  elif fullCMD == "groups":
    yield("...")
    yield('cut -d: -f1 /etc/group | sort | less')
  elif fullCMD == "cpu-info":
    yield("...")
    yield('lscpu | less')
  elif fullCMD == "hardware":
    yield("...")
    janit.print('This should take some time...')
    yield('sudo hwinfo --short | less') 
  elif fullCMD == "block-devices":
    yield('lsblk')
  else:
    return()

#tab completion for the test CMD
def tab_list(*args):
  fullCMDs = ['list users', 'list groups', 'list block-devices', 'list cpu-info', 'list hardware']
  cmdStr = " ".join(args)
  #groups: cut -d: -f1 /etc/group | sort | less
  #users: cut -d: -f1 /etc/passwd | less
  #janit.print(cmdStr)
  if cmdStr.strip().startswith('users'):
    fullCMDs.append("list users active")
  
  janit.debug("in tab def: " + str(args), Level=2)
  return fullCMDs


#############################################
####################SETUP####################
#############################################
def setup(args):
  fullCMD = " ".join(args)
  if fullCMD.lower() == "display":
    #alow root to use x11 session (Use term 0)
    #TODO: Let user know: non-network local connections being added to access control list
    janit.bashRun("xhost +local:", ctlTerm=True)
    yield 'export DISPLAY=:0'
    janit.print("\nDisplay setup")
    yield '...'
    
def tab_setup(*args):
  fullCMDs = ['setup display']
  cmdStr = " ".join(args)
  return fullCMDs
  
#############################################
####################Find#####################
#############################################

def find(args):
  fullCMD = " ".join(args)
  #janit.print(fullCMD)
  if fullCMD == "biggest folders":
    yield('du -sm ./* 2>/dev/null | sort -n')
  elif fullCMD == "biggest files":
    yield('find ./ -type f -printf "%s\t%p\\n" 2>/dev/null | sort -n | tail -18')
    
def tab_find(*args):
  fullCMDs = ['find biggest folders', 'find biggest files']
  return fullCMDs
    
#############################################
####################Kill#####################
#############################################

def kill(args):
  fullCMD = " ".join(args)
  #janit.print(fullCMD)
  if fullCMD == "gui-application":
    janit.print("\nLeft-click the broken application, Right-click to cancel")
    yield('xkill')
  #TODO
  #by process name (sort cpu%)
  #by pid 
  
def tab_kill(*args):
  return ['kill gui-application']
