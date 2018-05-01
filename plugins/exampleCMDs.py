#!/usr/bin/python3
import time

def test(*args):
  if len(args) == 1 and args[0] != "":
    pass
  #clear output 
  #readOut()
  #debug("???", Level=2)
  yield 'clear'
  yield 'echo "fish"'
  time.sleep(1)
  yield 'clear'
  yield 'echo hi'
  #lsOutput = readOut()
  
def _thing():
  pass

def tab_test(inputStr):
  return inputStr+"tab"




