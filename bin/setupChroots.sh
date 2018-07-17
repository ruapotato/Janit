#!/bin/bash
cd "$(dirname "$0")"
#check we have the machines linked
ln -s /chroots/* /var/lib/machines
for chrootDir in `ls /chroots`
do
  #check we have a chroot by looking if we have a /dev/
  checkFile=/chroots/$chrootDir/dev
  if [ -e "$checkFile"  ]; 
  then
    #echo "setting up systemd-nspawn for $chrootDir"
    echo "ran chrootScript" >> /NEW
    #systemctl start systemd-nspawn@$checkDir.service
    #sleep 1
    systemctl status systemd-nspawn@$checkDir.service >> /NEW
    echo "Overwriting nspawn with rbind (not)"
    #for mountThing in /dev/ /dev/pts /dev/shm /tmp /run
    #do
      #mount --rbind $mountThing /chroots/$chrootDir$mountThing
    #done
    echo "Running bash server in setup chroot"
    #chroot /chroots/$chrootDir /bashServer.py &
    machinectl shell root@$checkDir /bashServer.py &
  else
    echo "/chroots/$chrootDir/dev not found... skiping"
  fi
done

wait
