"""État du G1 en LECTURE SEULE : moteurs, batterie, carte principale, volume du service audio.

Ne joue aucun son, n'envoie aucune commande de mouvement. À lancer sur l'Orin, agent arrêté ou non.
"""
import sys
import time

sys.path.insert(0, '/home/unitree/unitree_sdk2_python')
from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_, BmsState_, MainBoardState_
from unitree_sdk2py.g1.audio.g1_audio_client import AudioClient

ChannelFactoryInitialize(0, 'eth0')
recu = {}
abonnements = []
for topic, type_, nom in [('rt/lowstate', LowState_, 'bas_niveau'),
                          ('rt/lf/bmsstate', BmsState_, 'batterie'),
                          ('rt/lf/mainboardstate', MainBoardState_, 'carte_principale')]:
    s = ChannelSubscriber(topic, type_)
    s.Init(lambda m, n=nom: recu.__setitem__(n, m), 10)
    abonnements.append(s)
time.sleep(4)

print('topics reçus :', sorted(recu) or 'AUCUN')
m = recu.get('bas_niveau')
if m:
    moteurs = m.motor_state[:29]
    temp = [max(x.temperature) if hasattr(x.temperature, '__len__') else x.temperature for x in moteurs]
    print(f'mode_machine {m.mode_machine}  mode_pr {m.mode_pr}')
    print(f'centrale inertielle rpy {[round(v, 3) for v in m.imu_state.rpy]}')
    print(f'températures moteurs {min(temp)} à {max(temp)} °C')
    print(f'tension moteurs {min(x.vol for x in moteurs):.1f} à {max(x.vol for x in moteurs):.1f} V')
    erreurs = [(i, x.motorstate) for i, x in enumerate(moteurs) if x.motorstate]
    print('moteurs en erreur :', erreurs or 'aucun')
b = recu.get('batterie')
if b:
    print(f'batterie {b.soc} %, courant {b.current}')
c = recu.get('carte_principale')
if c:
    print(f'carte principale : température {list(c.temperature)}, état {list(c.state)}, valeurs {[round(v, 2) for v in c.value]}')

a = AudioClient()
a.SetTimeout(5.0)
a.Init()
print('service audio, GetVolume :', a.GetVolume())
