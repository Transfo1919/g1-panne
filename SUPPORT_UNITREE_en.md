# Message for Unitree support (draft)

**Subject:** G1 EDU: built-in speaker silent, USB devices missing after main board replacement

Hello,

Our G1 EDU (29 DoF, Jetson Orin NX + Jetson Thor) had its main board replaced (the robot's main control board that holds the Unitree firmware; the Orin NX and Thor were not changed). All cables were reconnected
and the connections were checked by Unitree. Since then, several functions do not work.

**Robot:** serial number _to fill_, firmware 1.5.6, Vui_Service version _to fill_.
**Main board replacement date:** _to fill_. **Ticket:** _to fill_.

## 1. Built-in speaker is silent

- After the main board replacement we ran a firmware update: **sound was played during the update**.
- After the update, in normal use with the remote control, **no sound at all** (no mode change announcements).
- Test on 2026-12-18 with the official `unitree_sdk2_python`, no other audio program running:
  - `AudioClient.GetVolume()` returns `0`, volume 100.
  - `AudioClient.TtsMaker("test robot", 1)` returns `0`: **no sound**.
  - `AudioClient.PlayStream(...)` with a 1 s 880 Hz tone, PCM 16 kHz mono 16-bit, returns `(0, '')`: **no sound**.
- The audio service accepts every request without error, but nothing comes out of the speaker.

## 2. USB devices missing at boot

- Jetson Thor: at boot, the USB 2.0 hub on port 2 (three cameras) and the RealSense D435I (USB 3, port 1)
  were not detected. The hub came back only after being physically reconnected; the RealSense is still missing.
- Jetson Orin NX: our USB speaker (Anker PowerConf) is not detected; the kernel log shows no USB event
  besides the Wi-Fi adapter since boot.

## 3. Status that looks normal

- `rt/lowstate`: no motor error on the 29 joints, temperatures 32 to 46 °C, motor voltage about 51 V.
- `rt/lf/bmsstate`: 73 %, 50.7 V.
- `rt/lf/mainboardstate`: temperature 44 °C, `state[0] = 32`. **What does state 32 mean?**
- 192.168.123.161 and 192.168.123.164 reachable.

## Questions

1. Why does the voice service return success for `TtsMaker` and `PlayStream` while no sound is played?
2. The new main board holds the firmware: does it need a firmware reinstall, or a voice service (Vui_Service) update or configuration?
3. What does `mainboardstate.state = 32` mean?
4. Can the missing USB devices at boot be related to the main board replacement?

Thank you,
_name, company_
