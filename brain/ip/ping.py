#!/usr/bin/python3
import time

"""
This is what is used to auto indent
{<argumentLevel>: [<actual argument>, <suggestion>, <sentence>]}
put them in a list for multiple argument

"""

autoComp = ["IP",
[{"cmd":  ["ping", "ping", "ping"]}]]



def ping(IP, args):
  return ("timeout 100 ping " + IP + ";echo 'No ouput = failed to ping [THIS IS A BUG]'")

