#!/usr/bin/python3
import time

def test(args):
  yield 'clear'
  yield 'echo "' + str(args) + '"'
  
  for chroot in chroots(show='unsetup'):
    yield 'echo ' + chroot
  #yield("echo 'moved right'")
  #lsOutput = readOut()
  
def chroot(args):
  #yield 'tits'
  debug( bashServerList(), Level=2)
  yield 'echo "tits"'
  
  
def _thing():
  pass

def tab_test(*args):
  debug("in tab def: " + str(args), Level=2)
  fullCMDs = ['test example1','test if it works', 'testing']
  return fullCMDs




