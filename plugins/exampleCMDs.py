#!/usr/bin/python3
import time

def test(args):
  yield 'clear'
  yield 'echo "' + str(args) + '"'
  
  for chroot in chroots(show='unsetup'):
    yield 'echo ' + chroot

  
def chroot(args):
  #yield 'hello'
  debug( bashServerList(), Level=2)
  yield 'echo "hello"'
  
  
def _thing():
  pass

def tab_test(*args):
  debug("in tab def: " + str(args), Level=2)
  fullCMDs = ['test example1','test if it works', 'testing']
  return fullCMDs




