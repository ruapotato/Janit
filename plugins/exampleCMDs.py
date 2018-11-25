#!/usr/bin/python3
import time

def test(args):
  yield 'clear'
  yield 'echo "' + str(args) + '"'
  
  for chroot in chroots(show='unsetup'):
    yield 'echo ' + chroot

def enterTerm(args):
  print("focus set to bash, Ctrl+Down to enter menu")
  return (['...']) # you can also yield ... to enter terminal 
  
def chroot(args):
  #yield 'hello'
  debug( bashServerList(), Level=2)
  yield 'echo "hello"'
  
#not a command, this is a support function 
def _thing():
  pass

#tab completion
def tab_test(*args):
  debug("in tab def: " + str(args), Level=2)
  fullCMDs = ['test example1','test if it works', 'testing']
  return fullCMDs




