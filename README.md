# Panne du G1 après remplacement de la carte mère

Dossier de suivi de la panne du robot d'accueil Unitree G1 d'i-intérim.
Il sert à garder une trace datée des constats et à préparer les échanges avec le support Unitree.

Message prêt pour le support : [SUPPORT_UNITREE_en.md](SUPPORT_UNITREE_en.md).

Rapport de diagnostic : [DIAGNOSTIC_SON_USB_FR.pdf](DIAGNOSTIC_SON_USB_FR.pdf) et sa version anglaise pour Unitree
[DIAGNOSTIC_SON_USB_ENG.pdf](DIAGNOSTIC_SON_USB_ENG.pdf). Sources et données brutes : [diagnostic/](diagnostic/).

## Contexte

| | |
|---|---|
| Robot | Unitree G1 EDU, 29 articulations, PC de développement Jetson Orin NX + Jetson Thor |
| Intervention | **carte mère remplacée**, tous les câbles rebranchés |
| Vérification | branchements **vérifiés par Unitree** |
| Date du remplacement | _à compléter_ |
| Carte concernée | **carte principale du robot**, celle qui porte le firmware Unitree (contrôle des moteurs, service vocal). L'Orin et le Thor n'ont pas été changés |
| Référence du ticket Unitree | _à compléter_ |
| Firmware | 1.5.6 (relevé en novembre 2026) |

## Symptômes

| Élément | État le 18/12/2026 | Depuis |
|---|---|---|
| Haut-parleur intégré | **muet** : ni annonces de mode à la télécommande, ni synthèse vocale, ni son envoyé par le SDK. Parle seulement pendant les mises à jour firmware, y compris celle faite après le remplacement de la carte | vers le 17/11/2026, toujours présent |
| Haut-parleur USB Anker PowerConf (sur l'Orin) | **non détecté** : aucune connexion USB depuis le démarrage | 18/12/2026 |
| Hub USB des 3 caméras HBVCAM (sur le Thor, prise 2) | **absent au démarrage**, revenu après rebranchement | 18/12/2026 |
| Caméra du nez | revenue après rebranchement, mais sur une autre prise (2.3 au lieu de 2.1.2) | 18/12/2026 |
| Caméras des mains | absentes | 18/12/2026 |
| RealSense D435I (sur le Thor, USB 3) | **absente** | 18/12/2026 |
| _autres symptômes (marche, télécommande, application...)_ | _à compléter_ | |

## Ce qui fonctionne (relevé du 18/12/2026, robot démarré à 10 h 17)

- Orin NX (192.168.123.164) et carte de contrôle (192.168.123.161) joignables sur le réseau interne.
- État bas niveau (`rt/lowstate`) reçu : aucun moteur en erreur sur les 29, températures 32 à 46 °C,
  tension moteurs 50,5 à 51 V, centrale inertielle cohérente (robot immobile).
- Batterie (`rt/lf/bmsstate`) : 73 %, 50,7 V.
- Carte principale (`rt/lf/mainboardstate`) : 44 °C, état brut `32` (signification inconnue, à demander à Unitree).
- Service audio : répond aux requêtes, volume à 100.
- Visage (ESP32 sur le Thor) : détecté.
- Caméra UGREEN (tête) et son micro : détectés.

## Essais réalisés

### Haut-parleur intégré, 18/12/2026 (agent arrêté, aucun autre programme audio)

| Heure | Commande (SDK officiel `unitree_sdk2_python`) | Code retour | Son entendu |
|---|---|---|---|
| 10:45 | `AudioClient.GetVolume()` | 0, volume 100 | sans objet |
| 10:50:14 | `AudioClient.TtsMaker("test robot", 1)` | 0 | **rien** |
| 10:50:18 | `AudioClient.PlayStream("test", id, bip 880 Hz 1 s, PCM 16 kHz mono 16 bits)` | 0 | **rien** |

Conclusion : le service audio accepte les commandes sans erreur mais aucun son ne sort.
Le haut-parleur et son ampli fonctionnent (ils parlent pendant une mise à jour firmware).
Le défaut est donc entre le service vocal Unitree et la sortie audio, partie à laquelle nous n'avons pas accès.

### USB, 18/12/2026

- Orin : depuis le démarrage, le noyau n'a vu que la carte Wi-Fi sur le hub interne. Aucun Anker.
- Thor : au démarrage, seuls le hub de la prise 4 (ESP32 + UGREEN) et le Bluetooth étaient présents.
  Après rebranchement manuel : hub de la prise 2 revenu, une HBVCAM détectée. RealSense toujours absente.

Les relevés se refont avec [diag/](diag/) (lecture seule, ne fait aucun bruit ni mouvement).

## Questions pour Unitree

1. Pourquoi le service vocal répond 0 à `TtsMaker` et `PlayStream` sans rien jouer, alors que le son de mise à jour firmware sort ?
2. Que signifie l'état `32` de `rt/lf/mainboardstate` ?
3. La nouvelle carte principale porte le firmware : faut-il le réinstaller, ou configurer le service vocal (Vui_Service), après le remplacement ?
4. Les ports USB exposés (Orin et Thor) dépendent-ils de la carte remplacée ? Le hub et la RealSense absents au démarrage sont-ils liés ?

## Journal

| Date | Événement |
|---|---|
| ~17/11/2026 | haut-parleur intégré muet, passage au haut-parleur USB Anker |
| _à compléter_ | remplacement de la carte principale (firmware), branchements vérifiés par Unitree |
| _à compléter_ | mise à jour firmware après le remplacement : **son entendu pendant la mise à jour** ; ensuite, en utilisation à la télécommande, **aucun son** |
| 18/12/2026 10:17 | démarrage ; hub caméras, RealSense et Anker absents |
| 18/12/2026 10:40 | caméra du nez rebranchée en prise 2.3, liens refaits sur le Thor, suivi des visages reparti |
| 18/12/2026 10:50 | essai haut-parleur intégré : commandes acceptées, aucun son |
