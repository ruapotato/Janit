def getMimeType(fileName):
  command = "file --mime-type '" + fileName + "'"
  output = subprocess.getoutput(command)
  if ": " in output:
    return output.split(": ")[-1]
  else:
    return ""


def loadDesktopEntrys():
  
  #first find all the .desktops
  paths = []
  if os.path.isdir("/usr/share/applications/"):
    paths.append("/usr/share/applications/")
  if os.path.isdir(os.path.expanduser("~") + "/.local/share/applications/"):
    paths.append("~/.local/share/applications/")
  #paths = ["/usr/share/applications/", "~/.local/share/applications/"]
  #paths = ["~/.local/share/applications/"]
  desktopEntrysFiles = []
  for path in paths:
    path = os.path.expanduser(path)
    walk = list(os.walk(path))

    for entry in walk[0][-1]:
      desktopEntrysFiles.append(path + entry)
      
  for fullPath in desktopEntrysFiles:
    #skip non .desktops
    if not fullPath.endswith(".desktop"):
      continue
    fh = open(fullPath)
    tmpEntry = {}
    
    #read lines from file into tmpEntry
    try:
      desktopFileList = fh.readlines()
    except Exception:
      continue
    for line in desktopFileList:
      #TODO add support for multi entry .desktop files
      if line.startswith("[") and line != desktopFileList[0]:
        debug("Failed to load: " + fullPath + "\n" + line, Level=1)
        break #before we overwrite the right values ;)
      #skip bad lines/first line
      if "=" in line:
        tmpEntry[line.split('=')[0]] = " ".join(line.split('=')[1:]).strip()
      
    if tmpEntry != {}:
      #check tmpEntry has what we need
      keys = list(tmpEntry.keys())
      if 'Type' in keys and 'Name' in keys and 'Exec' in keys:
        nameFixed = tmpEntry['Name'].replace("\xad", "")
        #check if this is a app
        if tmpEntry['Type'] == 'Application':
          #setup min info
          desktopApplications[nameFixed] = {'Exec': tmpEntry['Exec']}
          #add Categories if available
          if 'Categories' in keys:
            desktopApplications[nameFixed]['Categories'] = tmpEntry['Categories'].strip(";").split(";")
            #add new categories to known categories
            for cat in desktopApplications[nameFixed]['Categories']:
              if cat not in list(applicationCategories.keys()):
                applicationCategories[cat] = [nameFixed]
              else:
                if nameFixed not in applicationCategories[cat]:
                  applicationCategories[cat].append(nameFixed)
          #add comment if available
          if 'Comment' in keys:
            desktopApplications[nameFixed]['Comment'] = tmpEntry['Comment']
          
          #setup MimeType per app
          if 'MimeType' in keys:
            foundMimes = tmpEntry['MimeType'].strip(";").split(";")
            desktopApplications[nameFixed]['MimeType'] = foundMimes
            for mime in foundMimes:
              if mime not in list(applicationByType.keys()):
                applicationByType[mime] = [nameFixed]
              elif nameFixed not in applicationByType[mime]:
                applicationByType[mime].append(nameFixed)
          else:
            desktopApplications[nameFixed]['MimeType'] = []
            
  #we hand a list of all desktop entrys... Lets load them in mem
  #debug(desktopApplications)
  debug(applicationByType)
  #debug(applicationCategories)


