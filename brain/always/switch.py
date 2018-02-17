#!/usr/bin/python3
import time

"""
This is what is used to auto indent
{<argumentLevel>: [<actual argument>, <suggestion>, <sentence>]}
put them in a list for multiple argument

"""
#TODO
#lookup users on system for auto comp.
autoComp = ["*",
[{"cmd":  ["switch", "switch User", "Switch User to "]}] ,


  [
    {"arg1": ["root", "root",  "root"]} 
  ]
]



def switch(fileName, args):
  if len(args) == 1:
    return 'su ' + args[0] + " -"
  else:
    return "echo 'switch <user>'"
  
