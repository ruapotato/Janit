import os

import time
import os
import sys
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

import curses
import fcntl
import termios
import pyte
import pty
import tty
#import importlib

#import ./Janit/*.py
#Something like: from Janit.* import *
scriptPath = os.path.dirname(os.path.realpath(__file__))

#I wish this worked, methods cannot see other methods
"""
from Janit.janitCORE import *
#setup initModules
importedCMD = []
coreImports = []
b4 = dir()
print(b4)
for Type in ['CORE','CMD']:
  for fileWithCMDs in os.listdir(scriptPath):
    if Type in fileWithCMDs:
      #filter stuff and we loaded janitCore already
      if "__" in fileWithCMDs or "janitCORE" in fileWithCMDs:
        continue
      print(fileWithCMDs)
      try:
        exec("from Janit." + fileWithCMDs.split(".")[0] + " import *")
      except Exception as e: 
        print("Error importing " + fileWithCMDs + "\n" + str(e))
        if "ewmhCORE" in fileWithCMDs:
          continue
        exit()
  if Type == "CORE":
    coreImports = dir()

after = dir()

#see what we imported
for cmd in after:
  if cmd in b4 or cmd in coreImports:
    continue
  if cmd.startswith("_"):
    continue
  importedCMD.append(cmd)

print(dir())

"""


########################################################
################### Import ./Janit/* ###################
########################################################

initModules = []
importedCMD = []

WM = True #TODO needs moved out of __init__
#setup initModules
for fileWithCMDs in os.listdir(scriptPath):

  #filter stuff
  if "__" in fileWithCMDs:
    continue
  #lol... builds somthing like:  ['rename', 'tell'] by reading ./plugins/*
  initModules.append(fileWithCMDs.split('.py')[0])

#TODO don't import files that use used names
sys.path.insert(0, scriptPath + '/plugins/')
for mod in initModules:
  #don't import ewmhCORE if we don't need it
  #if not WM and mod == "ewmhCORE":
  
  if not WM and mod == "ewmhCORE":
    debug("skipping: : " + mod, Level=2)
    continue
  modFile = scriptPath + "/" + mod + ".py"
  #debug(modFile, Level=2)
  script = ""
  for pythonLine in open(modFile).readlines(): 
    script = script + pythonLine
    #don't add CORE file defs to auto complete
    if pythonLine.strip().startswith('def') and "CORE" not in modFile:
      defName = pythonLine.split('def')[-1].split('(')[0].strip()
      if defName.startswith("_"):
        continue
      importedCMD.append(defName)
      debug('imported: ' + str(importedCMD))
  #debug("running: " + script, Level=2)
  try:
    exec(script)
  except Exception as e:
    debug('Error Loading ' + modFile, Level=3)
    debug(repr(e), Level=3)

lowerImportedCMD = [x.lower() for x in importedCMD]

#startup janit
loadUserConfig()
loadDesktopEntrys()
initCon()
