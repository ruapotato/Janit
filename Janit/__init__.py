import os

import time
import os
import sys
import signal
import threading
import subprocess
import re
import random
import struct
import importlib
import socket
import glob
import string
import signal
import mmap
import tempfile

#import curses
import fcntl
import termios
try:
  import pyte
except Exception:
  print("\nError finding pyte.\nTry running: sudo pip3 install pyte")
  exit()
import pty
import tty

try:
  import ewmh
  WM = True
except Exception:
  print("Error finding ewmh.\nTry running: sudo pip3 install ewmh")
  print("Disabled window manager")
  WM = False
#import importlib

#import ./Janit/*.py
#Something like: from Janit.* import *
scriptPath = os.path.dirname(os.path.realpath(__file__))



########################################################
################ Import ./Janit/core/* #################
########################################################

initModules = []
importedCMD = []


#setup initModules
for fileWithCMDs in os.listdir(scriptPath + "/core/"):

  #filter stuff
  if "__" in fileWithCMDs:
    continue
  #lol... builds somthing like:  ['rename', 'tell'] by reading ./plugins/*
  initModules.append(fileWithCMDs.split('.py')[0])

#TODO don't import files that use used names
sys.path.insert(0, scriptPath + '/core/')

for mod in initModules:
  #don't import ewmhCORE if we don't need it
  #if not WM and mod == "ewmhCORE":
  print("Loading: " + mod)
  if not WM and mod == "desktop":
    print("skipping: : " + mod)
    continue
  modFile = scriptPath + "/core/" + mod + ".py"
  #print(modFile)
  script = ""
  for pythonLine in open(modFile).readlines(): 
    script = script + pythonLine
    #don't add CORE file defs to auto complete
  #print("running: " + script)
  
  try:
    exec(script)
  except Exception as e:
    print('Error Loading ' + modFile)
    #Error loading, Exit with error
    raise e
    #exit()

lowerImportedCMD = [x.lower() for x in importedCMD]


