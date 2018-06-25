





def bashServerList():
  #bashServer.py will open socket files, List and add to open OSlist
  openSockets = glob.glob("/tmp/*_janit")
  OSlist = []
  for osSocket in openSockets:
    HopeThisIsNotAVirus = osSocket.split("/")[-1].split("_")[0]
    #TODO check this can be opened and looks... good?
    OSlist.append(HopeThisIsNotAVirus)
  return OSlist











#NOT USED
#returns a list of setup/unsetup chroots in ../chroots
#all = all chroots
#setup = only setup
#unsetup = only unsetup
def chroots(show="all"):
  chrootDir = "/chroots/"
  setupChroots = []
  unsetupChroots = []
  for chrootName in os.listdir(chrootDir):
    debug("chrootName: " + chrootName, Level=2)
    #check if chroot is setup or not
    if os.path.isfile(chrootDir + chrootName + "/dev/tty"):
      setupChroots.append(chrootName)
    else:
      unsetupChroots.append(chrootName)
  
  if show == "all":
    return setupChroots + unsetupChroots
  elif show == "setup":
    return setupChroots
  elif show == "unsetup":
    return unsetupChroots
  else:
    #lol
    debug("chroots(show='all/setup/unsetup') called wrong...", Level=2)
    
    

#setup unsetup chroots
def setupChroots():
  for chroot in chroots(show='unsetup'):
    pass
  #for i in dev sys proc
  pass

