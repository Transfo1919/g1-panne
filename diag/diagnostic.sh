#!/bin/bash
# Relevé de panne du G1, en LECTURE SEULE : aucun son, aucun mouvement, rien n'est modifié.
# À lancer sur l'Orin :  bash diagnostic.sh > releve_$(date +%F_%H%M).txt
ICI="$(cd "$(dirname "$0")" && pwd)"

echo "== heure"; TZ=Europe/Paris date; uptime
echo "== agent"; pgrep -af "main.py" | grep -v pgrep || echo "main.py non lancé"

echo "== orin : USB"; lsusb | grep -v -i "hub"
echo "== orin : événements USB depuis le démarrage"
journalctl -k -b 2>/dev/null | grep -i -E "usb [0-9-]+(\.[0-9]+)*: (new|USB disconnect|Product)|over-current" | tail -20
echo "== orin : cartes son"; cat /proc/asound/cards
echo "== orin : sortie par défaut"; pactl info 2>/dev/null | grep -i "default sink"

echo "== réseau interne"
for h in 161 164; do ping -c1 -W1 192.168.123.$h >/dev/null && echo "192.168.123.$h répond" || echo "192.168.123.$h MUET"; done

echo "== thor"
ssh -o ConnectTimeout=5 -o BatchMode=yes thor '
  lsusb | grep -v -i hub
  lsusb -t
  for n in ugreen nez main_gauche main_droite realsense; do
    printf "  %-12s : " $n; [ -e ~/cameras/$n ] && echo "présente -> $(readlink -f ~/cameras/$n)" || echo "ABSENTE"
  done
  ls /dev/serial/by-id/ 2>&1
  docker ps --format "{{.Names}} {{.Status}}"
  docker logs --since 2m g1_cameras 2>&1 | tail -2
  docker logs --since 2m g1_visage 2>&1 | tail -2
' 2>&1

echo "== état bas niveau et service audio"
python3 "$ICI/etat_robot.py"
