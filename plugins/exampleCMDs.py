#!/usr/bin/python3
import time

def test(args):
  yield 'clear'
  yield 'echo "' + str(args) + '"'
  time.sleep(1)
  
  #yield("echo 'moved right'")
  #lsOutput = readOut()
  

def _thing():
  pass

def tab_test(*args):
  debug("in tab def: " + str(args), Level=2)
  fullCMDs = ['test example1','test if it works', 'testing']
  return fullCMDs




