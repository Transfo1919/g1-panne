"""Schéma des deux chemins du son (draw.io), FR et EN : python schema_audio.py -> figures/<l>_fig3_audio.drawio"""
import html, os
T = {
 'fr': dict(t1='Mise à jour firmware', t2='Usage normal', a1='ota_box / boot_update<br><i>(arrêtés hors mise à jour)</i>',
            a2='Télécommande : annonces de mode<br>SDK : TtsMaker, PlayStream', s='vui_service + audio_player_service<br><i>en marche, répondent 0</i>',
            amp='Sortie audio de la carte principale<br>+ ampli', hp='Haut-parleur', ok='SON ENTENDU', ko='AUCUN SON',
            q='coupure ici ?', titre='3 - Deux chemins vers le même haut-parleur'),
 'en': dict(t1='Firmware update', t2='Normal use', a1='ota_box / boot_update<br><i>(stopped outside updates)</i>',
            a2='Remote: mode announcements<br>SDK: TtsMaker, PlayStream', s='vui_service + audio_player_service<br><i>running, return 0</i>',
            amp='Main board audio output<br>+ amplifier', hp='Speaker', ok='SOUND HEARD', ko='NO SOUND',
            q='break here?', titre='3 - Two paths to the same speaker'),
}
for l, t in T.items():
    c = []
    def box(i, x, y, w, h, txt, style):
        c.append(f'<mxCell id="{i}" value="{html.escape(txt)}" style="whiteSpace=wrap;html=1;fontSize=13;{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    def edge(i, a, b, style='', txt=''):
        c.append(f'<mxCell id="{i}" value="{html.escape(txt)}" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=block;strokeWidth=2;fontSize=12;{style}" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')
    std = 'rounded=1;fillColor=#f5f7fa;strokeColor=#3d4a5c;'
    box('titre', 20, 0, 700, 30, f'<b>{t["titre"]}</b>', 'text;align=left;fontSize=15;')
    box('l1', 20, 50, 180, 30, f'<b>{t["t1"]}</b>', 'text;align=left;')
    box('l2', 20, 190, 180, 30, f'<b>{t["t2"]}</b>', 'text;align=left;')
    box('a1', 20, 85, 230, 60, t['a1'], std)
    box('a2', 20, 225, 230, 60, t['a2'], std)
    box('s', 300, 225, 240, 60, t['s'], std)
    box('amp', 600, 150, 200, 60, t['amp'], std)
    box('hp', 860, 150, 130, 60, t['hp'], 'rounded=1;fillColor=#3d4a5c;fontColor=#ffffff;strokeColor=#3d4a5c;')
    box('ok', 860, 90, 130, 30, f'<b>✓ {t["ok"]}</b>', 'rounded=1;fillColor=#e6f4e8;strokeColor=#0aac23;fontColor=#0b6b1a;fontSize=12;')
    box('ko', 860, 240, 130, 30, f'<b>✗ {t["ko"]}</b>', 'rounded=1;fillColor=#fdeaea;strokeColor=#dc3c3d;fontColor=#a12122;fontSize=12;')
    edge('e1', 'a1', 'amp', 'strokeColor=#0aac23;')
    edge('e2', 'a2', 's', 'strokeColor=#3d4a5c;')
    edge('e3', 's', 'amp', 'strokeColor=#dc3c3d;dashed=1;', t['q'])
    edge('e4', 'amp', 'hp', 'strokeColor=#3d4a5c;')
    xml = ('<mxfile><diagram name="audio"><mxGraphModel grid="0" page="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
           + ''.join(c) + '</root></mxGraphModel></diagram></mxfile>')
    os.makedirs('figures', exist_ok=True)
    open(f'figures/{l}_fig3_audio.drawio', 'w', encoding='utf-8').write(xml)
