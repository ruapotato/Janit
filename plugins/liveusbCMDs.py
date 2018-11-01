#!/usr/bin/python3
import time

def test(args):
  yield 'clear'
  yield 'echo "' + str(args) + '"'
  
  for chroot in chroots(show='unsetup'):
    yield 'echo ' + chroot
  #yield("echo 'moved right'")
  #lsOutput = readOut()
  
def makeUsb(args):
  global objectOfAttention
  #debug("RRRRRRRRR: " + str(objectOfAttention[-1][-1]), Level=2)
  #yield "echo 'target: " + objectOfAttention + "'"
  
  if len(objectOfAttention) == 0:
    #create error user can see
    debug("Error. Set path to iso in menu...", Level=3)
    return
  yield 'clear'
  yield 'ls /dev/sd*'
  if len(args) == 0:
  #enter shell
    yield "..."
    yield 'read -p "WARNING this will run distroy data\nWhat device (sda,sdb,sdc,etc): " DEV;sudo dd bs=4M if="' + objectOfAttention[-1][-1]+'" of=/dev/$DEV count=10M status=progress; sync'
  else:
    yield 'echo "argument not implemented yet' + str(args) + '"'
    

#let you add a device as an arg 
#def tab_makeUsb(*args):
#  debug("in tab def: " + str(args), Level=2)
#  fullCMDs = ['test example1','test if it works', 'testing']
#  return fullCMDs




