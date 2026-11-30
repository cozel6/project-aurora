#!/usr/bin/env bash
# scripts/pi_net.sh - PE PI: porneste/opreste internet temporar prin Wi-Fi (wlan0),
# ca sa poti instala dependente offline, PASTRAND lab-ul pe Ethernet (eth0) izolat.
#   bash scripts/pi_net.sh on                  # Wi-Fi on + urca profilul salvat (auto-connect)
#   bash scripts/pi_net.sh on "SSID" "PAROLA"  # prima data: conecteaza la o retea noua
#   bash scripts/pi_net.sh off                 # Wi-Fi off + confirma izolarea
set -euo pipefail

MODE="${1:?Usage: bash scripts/pi_net.sh on|off [SSID PAROLA]}"

case "$MODE" in
  on)
    sudo nmcli radio wifi on
    if [ "$#" -ge 3 ]; then
      sudo nmcli device wifi rescan >/dev/null 2>&1 || true   # fara scan, nmcli nu stie key-mgmt
      sleep 4
      sudo nmcli device wifi connect "$2" password "$3"
    fi
    sleep 3
    echo ">> Test internet (wlan0):"
    if ping -c2 -W2 8.8.8.8 >/dev/null 2>&1; then
      echo "   OK - Pi are internet. eth0/lab ramane izolat."
    else
      echo "   FARA internet inca. Da SSID+parola: bash scripts/pi_net.sh on \"SSID\" \"PAROLA\"" >&2
      echo "   (daca e blocat rfkill/country: sudo raspi-config -> WLAN Country, apoi reboot)" >&2
      exit 1
    fi
    ;;
  off)
    sudo nmcli radio wifi off
    sleep 2
    echo ">> Verific izolarea:"
    if ping -c2 -W2 8.8.8.8 >/dev/null 2>&1; then
      echo "   ATENTIE: inca am internet! Lab-ul NU e izolat." >&2
      exit 1
    else
      echo "   OK - fara internet. Lab izolat din nou."
    fi
    ;;
  *)
    echo "Usage: bash scripts/pi_net.sh on|off [SSID PAROLA]" >&2
    exit 1
    ;;
esac
