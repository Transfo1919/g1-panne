"""Rapport de diagnostic PDF (FR et EN), même gabarit que le diagnostic « active mode ».

python diagnostic/figures.py fr && python diagnostic/figures.py en && python diagnostic/schema_audio.py (+ export draw.io)
python diagnostic/rapport.py   -> DIAGNOSTIC_SON_USB_FR.pdf, DIAGNOSTIC_SON_USB_ENG.pdf
"""
import os
from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

CSS = """
@page { size: A4; margin: 16mm 15mm; }
body { font-family: 'DejaVu Sans', 'Segoe UI', Arial, sans-serif; font-size: 10.2pt; color: #222; line-height: 1.42; }
h1 { font-size: 19pt; margin: 0 0 4px; color: #1a1a1a; }
h2 { font-size: 13pt; color: #3d4a5c; margin: 18px 0 6px; }
.date { color: #666; font-size: 9pt; margin-bottom: 6px; }
.concl { border-left: 4px solid #d03b3b; padding: 4px 0 4px 18px; color: #555; margin: 8px 0 10px; }
h2 { break-after: avoid; }
table { page-break-inside: avoid; border-collapse: collapse; width: 100%; margin: 6px 0 8px; font-size: 9pt; }
th { background: #3d4a5c; color: #fff; text-align: left; padding: 5px 7px; font-weight: bold; }
td { padding: 4px 7px; border: 1px solid #c9ced6; vertical-align: top; }
tr:nth-child(even) td { background: #eef1f6; }
code { font-family: 'DejaVu Sans Mono', Consolas, monospace; font-size: 8.6pt; background: #f2f2f2; padding: 0 2px; }
ul { margin: 4px 0 6px 0; }
li { margin: 2px 0; }
.fig { text-align: center; margin: 14px 0 4px; page-break-inside: avoid; }
.fig img { max-width: 100%; }
.cap { color: #666; text-align: center; font-size: 9.2pt; margin-bottom: 12px; }
.saut { page-break-before: always; }
.note { color: #666; font-size: 8.6pt; }
"""

FR = dict(
fichier='DIAGNOSTIC_SON_USB_FR.pdf',
html="""
<h1>Diagnostic : G1 EDU, haut-parleur muet et périphériques USB absents</h1>
<div class="date">Date : 2026-12-18</div>
<p>Contexte : la carte principale du robot (celle qui porte le firmware Unitree) a été remplacée et tous les
câbles rebranchés ; les branchements ont été vérifiés par Unitree. Une mise à jour firmware a ensuite été faite.
Depuis, le haut-parleur intégré ne parle plus en usage normal, et plusieurs appareils USB n'étaient pas détectés
au démarrage du 18/12. Relevés faits à distance, robot debout immobile, agent arrêté.</p>

<h2>Conclusion (étayée par les mesures)</h2>
<div class="concl">
<p><b>Deux pannes distinctes.</b></p>
<p><b>1. Son.</b> La chaîne physique fonctionne : le haut-parleur a parlé pendant la mise à jour firmware faite
<i>après</i> le remplacement de la carte. En usage normal, les deux services vocaux du robot sont en marche
(<code>vui_service</code>, <code>audio_player_service</code>) et acceptent chaque commande avec le code 0, mais
aucun son ne sort, ni pour nos commandes, ni pour les annonces de mode de la télécommande. Le défaut se situe
entre ces services et la sortie audio de la nouvelle carte : une configuration de la carte principale, pas un câble.</p>
<p><b>2. USB.</b> Sur le Thor, le hub des caméras et le hub USB 3 n'ont pas été vus au démarrage et sont apparus
à 10:25:40, à l'instant exact où ils ont été rebranchés à la main : connecteurs mal enfichés au remontage, pas une
panne électronique. La RealSense et le haut-parleur USB Anker n'ont jamais été détectés : câble ou alimentation.</p>
</div>
<p>Le reste du robot est sain : 29 moteurs sans erreur, températures 32 à 49 °C, batterie 73 %,
réseau interne joignable (192.168.123.161 et .164).</p>

<h2>Preuves : le son</h2>
<p>Essai du 18/12/2026, SDK officiel <code>unitree_sdk2_python</code>, aucun autre programme audio en marche
(fichier <code>donnees/essai_audio_1050.txt</code>) :</p>
<table>
<tr><th>heure</th><th>commande</th><th>réponse du robot</th><th>son entendu sur place</th></tr>
<tr><td>10:45</td><td><code>AudioClient.GetVolume()</code></td><td>0, volume 100</td><td>sans objet</td></tr>
<tr><td>10:50:14</td><td><code>TtsMaker("test robot", 1)</code> (synthèse vocale intégrée)</td><td>0</td><td><b>rien</b></td></tr>
<tr><td>10:50:18</td><td><code>PlayStream</code> bip 880 Hz 1 s, PCM 16 kHz mono 16 bits</td><td>(0, '')</td><td><b>rien</b></td></tr>
<tr><td>après la mise à jour</td><td>annonces de mode à la télécommande</td><td>sans objet</td><td><b>rien</b></td></tr>
<tr><td>après le remplacement</td><td>mise à jour firmware</td><td>sans objet</td><td><b>son entendu</b></td></tr>
</table>
<p>État des services internes (<code>robot_state.ServiceList()</code>, fichier <code>donnees/services_robot_state.txt</code>) :
27 services en marche, 6 arrêtés. Les arrêtés sont ceux attendus hors mise à jour ou non utilisés :
<code>ota_box</code>, <code>boot_update</code>, <code>lidar_driver</code>, <code>unitree_slam</code>,
<code>auto_test_arm</code>, <code>auto_test_low</code>.</p>
<table>
<tr><th>service</th><th>rôle supposé</th><th>état</th></tr>
<tr><td><code>vui_service</code></td><td>voix, synthèse vocale, annonces</td><td>en marche</td></tr>
<tr><td><code>audio_player_service</code></td><td>lecture des sons</td><td>en marche</td></tr>
<tr><td><code>ota_box</code>, <code>boot_update</code></td><td>mise à jour firmware (chemin qui, lui, produit du son)</td><td>arrêtés (normal hors mise à jour)</td></tr>
</table>
<p class="note">« En marche » = <code>status 0</code> : c'est l'état que <code>robot_state</code> se donne à lui-même alors qu'il répond,
et celui de tous les services visiblement actifs. Interprétation à confirmer par Unitree.</p>

<h2>Preuves : l'USB</h2>
<p>Journal noyau du démarrage en cours (fichier <code>donnees/usb_noyau.txt</code>, heures de Paris) :</p>
<table>
<tr><th>heure</th><th>machine</th><th>événement</th></tr>
<tr><td>10:17 (démarrage)</td><td>Thor</td><td>présents : Bluetooth, hub prise 4 (visage ESP32 en 4.1, caméra UGREEN en 4.2), hub USB 3 vide</td></tr>
<tr><td>10:17 (démarrage)</td><td>Orin</td><td>présents : hub interne et carte Wi-Fi seulement. Pas d'Anker</td></tr>
<tr><td>10:25:40</td><td>Thor</td><td>hub des caméras (prise 2) et hub USB 3 (prise 1) apparaissent : <b>rebranchement manuel</b></td></tr>
<tr><td>10:26:41</td><td>Thor</td><td>caméra HBVCAM en 2.2 (débranchée et rebranchée à 10:26:42)</td></tr>
<tr><td>10:42:01 / 10:42:05</td><td>Thor</td><td>caméra débranchée de 2.2, rebranchée en 2.3 (c'est la caméra du nez)</td></tr>
<tr><td>jusqu'à 11:25</td><td>Thor, Orin</td><td>RealSense D435I et Anker PowerConf : <b>jamais détectés</b></td></tr>
</table>

<h2>Origine probable (lien avec l'intervention)</h2>
<p><b>Son.</b> La mise à jour firmware a son propre chemin vers le haut-parleur et il fonctionne. Les services
vocaux, eux, tournent mais n'atteignent pas la sortie audio. Sur une carte neuve, l'étape qui relie ces services
à la sortie audio (choix du périphérique de sortie, activation de l'ampli, configuration audio du firmware) n'a
probablement pas été faite ou pas été reprise par la mise à jour : c'est une étape de mise en service après
remplacement de pièce, comme pour un actionneur remplacé.</p>
<p><b>USB.</b> Au remontage, les connecteurs du hub des caméras et du hub USB 3 étaient mal enfichés : ils ont
fonctionné dès qu'on les a rebranchés. La RealSense et l'Anker sont probablement dans le même cas.</p>

<h2>Solution</h2>
<ul>
<li><b>Son :</b> demander à Unitree de vérifier et refaire la configuration audio de la nouvelle carte principale
(sortie de <code>audio_player_service</code> et <code>vui_service</code>), ou de réinstaller la partie audio du firmware.</li>
<li><b>Limite :</b> ces services tournent sur la carte de contrôle fermée (192.168.123.161) : pas d'accès SSH, pas
d'outil public pour les configurer. Seul Unitree peut intervenir.</li>
<li><b>En attendant :</b> l'agent parle par le haut-parleur USB Anker, qu'il faut allumer et brancher sur l'Orin.</li>
<li><b>USB :</b> renficher fermement la RealSense et l'Anker ; remettre la caméra du nez sur sa prise d'origine
(2.1.2) quand c'est possible (elle est provisoirement en 2.3, liens refaits sur le Thor).</li>
</ul>

<h2>Ce qui a été écarté par les mesures</h2>
<table>
<tr><th>hypothèse</th><th>verdict</th><th>preuve</th></tr>
<tr><td>haut-parleur ou ampli hors service</td><td>écarté</td><td>son pendant la mise à jour firmware après le remplacement</td></tr>
<tr><td>câble du haut-parleur débranché</td><td>écarté</td><td>même preuve ; branchements vérifiés par Unitree</td></tr>
<tr><td>volume à zéro</td><td>écarté</td><td><code>GetVolume</code> = 100</td></tr>
<tr><td>service vocal arrêté</td><td>écarté</td><td><code>vui_service</code> et <code>audio_player_service</code> en marche</td></tr>
<tr><td>commande refusée ou mauvais format</td><td>écarté</td><td>code 0 à chaque commande ; format PCM 16 kHz mono 16 bits</td></tr>
<tr><td>notre programme (agent)</td><td>écarté</td><td>agent arrêté pendant l'essai ; les annonces de la télécommande sont muettes aussi</td></tr>
<tr><td>défaut général de la carte ou des moteurs</td><td>écarté</td><td>29 moteurs sans erreur, état bas niveau normal (fig. 2)</td></tr>
<tr><td>hub des caméras en panne</td><td>écarté</td><td>il fonctionne dès le rebranchement (fig. 1)</td></tr>
</table>

<h2>Questions ouvertes pour Unitree</h2>
<ul>
<li>Que signifie l'état <code>32</code> remonté par <code>rt/lf/mainboardstate</code> ?</li>
<li>La mise à jour firmware reconfigure-t-elle la sortie audio d'une carte principale neuve, ou faut-il une procédure à part ?</li>
</ul>

<div class="saut"></div>
<h2>Figures</h2>
<div class="fig"><img src="figures/fr_fig1_usb.png"></div>
<div class="cap">Fig. 1 : appareils USB détectés au cours de la matinée. Le hub des caméras n'apparaît qu'au rebranchement manuel de 10:25:40.</div>
<div class="fig"><img src="figures/fr_fig2_moteurs.png"></div>
<div class="cap">Fig. 2 : température maximale par articulation à 11:23 ; aucun moteur en erreur.</div>
<div class="fig"><img src="figures/fr_fig3_audio.png"></div>
<div class="cap">Fig. 3 : le chemin de la mise à jour firmware produit du son ; celui de l'usage normal non, alors que les services répondent.</div>
<p class="note">Données brutes : dossier <code>diagnostic/donnees/</code>. Relevés refaisables en lecture seule avec <code>diag/diagnostic.sh</code>.</p>
""")

EN = dict(
fichier='DIAGNOSTIC_SON_USB_ENG.pdf',
html="""
<h1>Diagnosis: G1 EDU, silent speaker and missing USB devices</h1>
<div class="date">Date: 2026-12-18</div>
<p>Context: the robot's main board (the one holding the Unitree firmware) was replaced and all cables were
reconnected; the connections were checked by Unitree. A firmware update was done afterwards. Since then the
built-in speaker no longer plays in normal use, and several USB devices were not detected at the 2026-12-18 boot.
Readings taken remotely, robot standing still, our application stopped.</p>

<h2>Conclusion (supported by the data)</h2>
<div class="concl">
<p><b>Two separate faults.</b></p>
<p><b>1. Sound.</b> The physical chain works: the speaker played during the firmware update done <i>after</i>
the board replacement. In normal use, both voice services are running (<code>vui_service</code>,
<code>audio_player_service</code>) and accept every request with code 0, but no sound comes out, neither for our
requests nor for the remote control's mode announcements. The fault lies between these services and the audio
output of the new board: a main board configuration, not a cable.</p>
<p><b>2. USB.</b> On the Thor, the camera hub and the USB 3 hub were not seen at boot and appeared at 10:25:40,
the exact moment they were reconnected by hand: connectors not fully seated after reassembly, not an electronic
fault. The RealSense and the Anker USB speaker were never detected: cable or power.</p>
</div>
<p>The rest of the robot is healthy: 29 motors with no error, temperatures 32 to 49 °C, battery 73 %,
internal network reachable (192.168.123.161 and .164).</p>

<h2>Evidence: sound</h2>
<p>Test on 2026-12-18, official <code>unitree_sdk2_python</code>, no other audio program running
(file <code>donnees/essai_audio_1050.txt</code>):</p>
<table>
<tr><th>time</th><th>request</th><th>robot reply</th><th>sound heard on site</th></tr>
<tr><td>10:45</td><td><code>AudioClient.GetVolume()</code></td><td>0, volume 100</td><td>n/a</td></tr>
<tr><td>10:50:14</td><td><code>TtsMaker("test robot", 1)</code> (built-in TTS)</td><td>0</td><td><b>nothing</b></td></tr>
<tr><td>10:50:18</td><td><code>PlayStream</code> 880 Hz tone 1 s, PCM 16 kHz mono 16-bit</td><td>(0, '')</td><td><b>nothing</b></td></tr>
<tr><td>after the update</td><td>mode announcements with the remote</td><td>n/a</td><td><b>nothing</b></td></tr>
<tr><td>after the replacement</td><td>firmware update</td><td>n/a</td><td><b>sound heard</b></td></tr>
</table>
<p>Internal services (<code>robot_state.ServiceList()</code>, file <code>donnees/services_robot_state.txt</code>):
27 running, 6 stopped. The stopped ones are those expected outside an update or unused:
<code>ota_box</code>, <code>boot_update</code>, <code>lidar_driver</code>, <code>unitree_slam</code>,
<code>auto_test_arm</code>, <code>auto_test_low</code>.</p>
<table>
<tr><th>service</th><th>assumed role</th><th>state</th></tr>
<tr><td><code>vui_service</code></td><td>voice, TTS, announcements</td><td>running</td></tr>
<tr><td><code>audio_player_service</code></td><td>sound playback</td><td>running</td></tr>
<tr><td><code>ota_box</code>, <code>boot_update</code></td><td>firmware update (the path that does produce sound)</td><td>stopped (normal outside updates)</td></tr>
</table>
<p class="note">"Running" = <code>status 0</code>: the state <code>robot_state</code> reports for itself while answering,
and that of every visibly active service. Interpretation to be confirmed by Unitree.</p>

<h2>Evidence: USB</h2>
<p>Kernel log of the current boot (file <code>donnees/usb_noyau.txt</code>, Paris time):</p>
<table>
<tr><th>time</th><th>computer</th><th>event</th></tr>
<tr><td>10:17 (boot)</td><td>Thor</td><td>present: Bluetooth, port 4 hub (face ESP32 on 4.1, UGREEN camera on 4.2), empty USB 3 hub</td></tr>
<tr><td>10:17 (boot)</td><td>Orin</td><td>present: internal hub and Wi-Fi adapter only. No Anker</td></tr>
<tr><td>10:25:40</td><td>Thor</td><td>camera hub (port 2) and USB 3 hub (port 1) appear: <b>manual reconnection</b></td></tr>
<tr><td>10:26:41</td><td>Thor</td><td>HBVCAM camera on 2.2 (unplugged and replugged at 10:26:42)</td></tr>
<tr><td>10:42:01 / 10:42:05</td><td>Thor</td><td>camera unplugged from 2.2, plugged into 2.3 (nose camera)</td></tr>
<tr><td>until 11:25</td><td>Thor, Orin</td><td>RealSense D435I and Anker PowerConf: <b>never detected</b></td></tr>
</table>

<h2>Likely origin (link with the repair)</h2>
<p><b>Sound.</b> The firmware update has its own path to the speaker and it works. The voice services run but do
not reach the audio output. On a new board, the step that connects these services to the audio output (output
device selection, amplifier enable, firmware audio configuration) was probably not done, or not restored by the
update: a commissioning step after a part swap, as for a replaced actuator.</p>
<p><b>USB.</b> After reassembly, the camera hub and USB 3 hub connectors were not fully seated: they worked as soon
as they were reconnected. The RealSense and the Anker are probably in the same situation.</p>

<h2>Solution</h2>
<ul>
<li><b>Sound:</b> ask Unitree to check and redo the audio configuration of the new main board (output of
<code>audio_player_service</code> and <code>vui_service</code>), or to reinstall the audio part of the firmware.</li>
<li><b>Limitation:</b> these services run on the closed control board (192.168.123.161): no SSH, no public tool to
configure them. Only Unitree can do it.</li>
<li><b>Meanwhile:</b> our application speaks through the Anker USB speaker, which must be switched on and plugged into the Orin.</li>
<li><b>USB:</b> firmly reseat the RealSense and the Anker; put the nose camera back on its original port (2.1.2)
when possible (it is temporarily on 2.3, links updated on the Thor).</li>
</ul>

<h2>What was ruled out by the data</h2>
<table>
<tr><th>hypothesis</th><th>verdict</th><th>evidence</th></tr>
<tr><td>speaker or amplifier dead</td><td>ruled out</td><td>sound during the firmware update after the replacement</td></tr>
<tr><td>speaker cable disconnected</td><td>ruled out</td><td>same evidence; connections checked by Unitree</td></tr>
<tr><td>volume at zero</td><td>ruled out</td><td><code>GetVolume</code> = 100</td></tr>
<tr><td>voice service stopped</td><td>ruled out</td><td><code>vui_service</code> and <code>audio_player_service</code> running</td></tr>
<tr><td>request rejected or wrong format</td><td>ruled out</td><td>code 0 on every request; PCM 16 kHz mono 16-bit</td></tr>
<tr><td>our application</td><td>ruled out</td><td>stopped during the test; remote control announcements are silent too</td></tr>
<tr><td>general board or motor fault</td><td>ruled out</td><td>29 motors with no error, normal low-level state (fig. 2)</td></tr>
<tr><td>camera hub dead</td><td>ruled out</td><td>works as soon as reconnected (fig. 1)</td></tr>
</table>

<h2>Open questions for Unitree</h2>
<ul>
<li>What does state <code>32</code> reported by <code>rt/lf/mainboardstate</code> mean?</li>
<li>Does a firmware update reconfigure the audio output of a new main board, or is a separate procedure needed?</li>
</ul>

<div class="saut"></div>
<h2>Figures</h2>
<div class="fig"><img src="figures/en_fig1_usb.png"></div>
<div class="cap">Fig. 1: USB devices detected during the morning. The camera hub only appears at the manual reconnection at 10:25:40.</div>
<div class="fig"><img src="figures/en_fig2_moteurs.png"></div>
<div class="cap">Fig. 2: maximum temperature per joint at 11:23; no motor in error.</div>
<div class="fig"><img src="figures/en_fig3_audio.png"></div>
<div class="cap">Fig. 3: the firmware update path produces sound; the normal-use path does not, although the services answer.</div>
<p class="note">Raw data: folder <code>diagnostic/donnees/</code>. Readings can be redone read-only with <code>diag/diagnostic.sh</code>.</p>
""")

if __name__ == '__main__':
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=CHROME)
        page = nav.new_page()
        for doc in (FR, EN):
            chemin = os.path.join(ICI, '_tmp.html')
            with open(chemin, 'w', encoding='utf-8') as f:
                f.write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{doc["html"]}</body></html>')
            page.goto('file:///' + chemin.replace('\\', '/'))
            page.pdf(path=os.path.join(os.path.dirname(ICI), doc['fichier']), format='A4', print_background=True,
                     margin=dict(top='16mm', bottom='16mm', left='15mm', right='15mm'))
            os.remove(chemin)
            print('ok', doc['fichier'])
        nav.close()
