"""Figures du diagnostic, à partir des relevés de donnees/.

python diagnostic/figures.py fr|en   -> diagnostic/figures/<langue>_fig*.png
"""
import json
import os
import sys
from datetime import datetime, timedelta

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ICI = os.path.dirname(os.path.abspath(__file__))
DON = os.path.join(ICI, 'donnees')
SORTIE = os.path.join(ICI, 'figures')
BLEU, ORANGE = '#257de0', '#f47230'          # slots 1 et 2 de la palette validée
TEXTE, TEXTE2, GRILLE = '#191919', '#666666', '#e6e6e6'
LANGUE = sys.argv[1] if len(sys.argv) > 1 else 'fr'

T = {
    'fr': dict(
        f1_titre="1 - USB du Thor : le hub des caméras n'apparaît qu'au rebranchement manuel",
        f1_boot='démarrage du robot', f1_rebr='rebranchement\nmanuel',
        f1_jamais='jamais détecté', f1_boot_l='présent dès le démarrage', f1_apres='présent seulement après rebranchement',
        f1_heure='heure (Paris), 18/12/2026',
        lignes=['Bluetooth (Thor)', 'Visage ESP32 (Thor, 4.1)', 'Caméra UGREEN (Thor, 4.2)',
                'Hub caméras (Thor, prise 2)', 'Caméra du nez (Thor, 2.2 puis 2.3)',
                'RealSense D435I (Thor)', 'Anker PowerConf (Orin)'],
        f2_titre='2 - Moteurs : 29 articulations, aucune erreur, températures normales (11:23)',
        f2_y='température max (°C)', f2_note='état moteur = 0 sur les 29 articulations',
    ),
    'en': dict(
        f1_titre='1 - Thor USB: the camera hub only appears after a manual reconnection',
        f1_boot='robot boot', f1_rebr='manual\nreconnection',
        f1_jamais='never detected', f1_boot_l='present from boot', f1_apres='present only after reconnection',
        f1_heure='time (Paris), 2026-12-18',
        lignes=['Bluetooth (Thor)', 'Face ESP32 (Thor, 4.1)', 'UGREEN camera (Thor, 4.2)',
                'Camera hub (Thor, port 2)', 'Nose camera (Thor, 2.2 then 2.3)',
                'RealSense D435I (Thor)', 'Anker PowerConf (Orin)'],
        f2_titre='2 - Motors: 29 joints, no error, normal temperatures (11:23)',
        f2_y='max temperature (°C)', f2_note='motor state = 0 on all 29 joints',
    ),
}[LANGUE]

ARTICULATIONS = ['L hip P', 'L hip R', 'L hip Y', 'L knee', 'L ankle P', 'L ankle R',
                 'R hip P', 'R hip R', 'R hip Y', 'R knee', 'R ankle P', 'R ankle R',
                 'waist Y', 'waist R', 'waist P',
                 'L sh P', 'L sh R', 'L sh Y', 'L elbow', 'L wr R', 'L wr P', 'L wr Y',
                 'R sh P', 'R sh R', 'R sh Y', 'R elbow', 'R wr R', 'R wr P', 'R wr Y']


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color('#bbbbbb')
    ax.tick_params(colors=TEXTE2, labelsize=9)


def h(hms):
    return datetime(2026, 12, 18, *map(int, hms.split(':')))


def fig_usb():
    fin = h('11:25:00')
    boot = h('10:17:40')
    # (ligne, début, fin, couleur) ; heures de Paris lues dans donnees/usb_noyau.txt (Thor : UTC+8 - 7 h)
    barres = [
        (0, boot, fin, BLEU), (1, boot, fin, BLEU), (2, boot, fin, BLEU),
        (3, h('10:25:40'), fin, ORANGE),
        (4, h('10:26:41'), h('10:42:01'), ORANGE), (4, h('10:42:05'), fin, ORANGE),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 3.9), dpi=160)
    for ligne, a, b, c in barres:
        ax.barh(ligne, b - a, left=a, height=0.5, color=c, edgecolor='white', linewidth=2)
    for ligne in (5, 6):
        ax.text(boot + timedelta(minutes=1), ligne, T['f1_jamais'], va='center', fontsize=9, color=TEXTE2, style='italic')
    for x, lab, cote in ((boot, T['f1_boot'], 'right'), (h('10:25:40'), T['f1_rebr'], 'left')):
        ax.axvline(x, color='#999999', lw=1, ls='--')
        dx = timedelta(seconds=-30 if cote == 'right' else 30)
        ax.text(x + dx, -0.75, lab.replace('\n', ' '), ha=cote, va='center', fontsize=8.5, color=TEXTE2)
    ax.set_yticks(range(7), T['lignes'])
    ax.set_ylim(6.6, -1.1)
    ax.set_xlim(h('10:05:00'), fin)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    ax.xaxis.set_major_locator(mdates.MinuteLocator(byminute=range(0, 60, 10)))
    ax.grid(axis='x', color=GRILLE)
    ax.set_axisbelow(True)
    ax.set_xlabel(T['f1_heure'], color=TEXTE2, fontsize=9)
    style(ax)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLEU, label=T['f1_boot_l']), Patch(color=ORANGE, label=T['f1_apres'])],
              loc='lower right', fontsize=8.5, frameon=False)
    ax.set_title(T['f1_titre'], fontsize=11, fontweight='bold', color=TEXTE, loc='left')
    fig.tight_layout()
    fig.savefig(os.path.join(SORTIE, f'{LANGUE}_fig1_usb.png'))


def fig_moteurs():
    d = json.load(open(os.path.join(DON, 'moteurs_1123.json'), encoding='utf-8'))
    temp = [max(m['temp']) for m in d['moteurs']]
    assert all(m['etat'] == 0 for m in d['moteurs'])
    fig, ax = plt.subplots(figsize=(9.5, 3.4), dpi=160)
    ax.bar(range(29), temp, color=BLEU, width=0.72, edgecolor='white', linewidth=1)
    ax.set_xticks(range(29), ARTICULATIONS, rotation=70, fontsize=7.5)
    ax.set_ylim(0, 60)
    ax.set_ylabel(T['f2_y'], color=TEXTE2, fontsize=9)
    ax.grid(axis='y', color=GRILLE)
    ax.set_axisbelow(True)
    for i in (temp.index(max(temp)), temp.index(min(temp))):
        ax.text(i, temp[i] + 1, f'{temp[i]}', ha='center', fontsize=8, color=TEXTE)
    ax.text(28.5, 56, T['f2_note'], ha='right', fontsize=8.5, color=TEXTE2, style='italic')
    style(ax)
    ax.set_title(T['f2_titre'], fontsize=11, fontweight='bold', color=TEXTE, loc='left')
    fig.tight_layout()
    fig.savefig(os.path.join(SORTIE, f'{LANGUE}_fig2_moteurs.png'))


if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True)
    fig_usb()
    fig_moteurs()
    print('ok', LANGUE)
