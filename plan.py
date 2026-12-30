"""Le plan du port sert à compter les habitants. Les distances ne modifient pas le risque."""

from modele import SEUIL, TOURS, DUREE


# Centre et inclinaison des 10 quartiers sur la carte.
QUARTIERS = [(62, 100, -12), (202, 80, -5), (344, 94, 12), (490, 114, 6),
             (628, 84, -10), (62, 320, -10), (201, 300, 1), (339, 324, 13),
             (481, 365, 9), (619, 372, -8)]


def quartier(etats, centre):
    x, y, angle = centre
    dessin = [f'<g transform="translate({x} {y}) rotate({angle})">']
    for a in [-57, 6]:
        for b in [-57, 6]:
            dessin.append(f'<rect x="{a}" y="{b}" width="51" height="51" rx="4" fill="#e1ddc9" stroke="#cbc7b6"/>')

    # On laisse une rue entre 2 rangées de 5 maisons.
    for i, etat in enumerate(etats):
        colonne, ligne = i % 10, i // 10
        a = -50 + 9 * colonne + 19 * (colonne // 5)
        b = -50 + 9 * ligne + 19 * (ligne // 5)
        if etat > 0:
            dessin.append(f'<g transform="translate({a} {b})"><circle r="6" fill="#c93523" stroke="white"/><path d="M-3 0H3 M0 -3V3" stroke="white" stroke-width="1.8"/></g>')
        elif etat == -1:
            dessin.append(f'<rect x="{a-3}" y="{b-3}" width="6" height="6" fill="#007462"/>')
        else:
            dessin.append(f'<circle cx="{a}" cy="{b}" r="2.65" fill="#536676"/>')
    return "".join(dessin) + "</g>"


def plan(etats):
    carte = ["""<svg viewBox="0 0 784 454" xmlns="http://www.w3.org/2000/svg" class="carte"
        role="img" aria-label="Plan du port. 1 marque par habitant. Les croix rouges indiquent les personnes contagieuses.">
    <defs>
      <pattern id="vagues" width="49" height="21" patternUnits="userSpaceOnUse">
        <path d="M1 4h15m17 9h6" stroke="#72b3c2" opacity=".55" stroke-linecap="round"/>
      </pattern>
      <pattern id="parc" width="16" height="16" patternUnits="userSpaceOnUse">
        <rect width="16" height="16" fill="#c1d9a8"/><circle cx="7" cy="8" r="3.3" fill="#97be8b"/>
      </pattern>
    </defs>
    <rect width="784" height="454" fill="#a9d8df"/>
    <rect width="784" height="454" fill="url(#vagues)"/>
    <g fill="#f8f4e7" stroke="#5d959c" stroke-width="2">
      <path d="M-9 -5H753L724 46L734 92L710 139L672 161L579 178L553 203L461 196L381 176L273 151L165 155L-9 193Z"/>
      <path d="M-9 259L147 227L260 233L373 258L465 288L544 296L652 280L699 304L738 371L723 424L751 460H-9Z"/>
    </g>
    <path d="M0 199L166 163L271 159L459 204L557 211L583 185L676 169L715 145M0 252L147 219L260 225L375 250L465 280L544 288L652 272L705 298L747 370" fill="none" stroke="#d7eff0" stroke-width="2"/>
    <path d="M-5 225Q174 177 268 194T451 240Q507 257 573 241L792 194" fill="none" stroke="#457f90" stroke-dasharray="6 7" stroke-width="1.5"/>
    <g fill="url(#parc)">
      <path d="M0 0H126L128 21L0 47ZM277 0H540L536 53L424 43L359 22H277ZM564 1H658L564 21Z"/>
      <path d="M0 401L101 380L111 454H0ZM119 376L257 373L270 454H131ZM280 403L394 428L391 454H280ZM686 314L725 375L709 431L685 428Z"/>
    </g>
    <g fill="none" stroke="#d0ccb7" stroke-width="4">
      <path d="M119 0L148 158M270 0L274 151M425 0L409 182M546 0L565 188M127 232L131 378M277 241L262 399M426 278L405 454M553 300L543 454"/>
      <path d="M0 177L159 145L272 141L458 185L553 193L571 167L694 144M0 271L147 239L259 245L371 270L465 300L542 308L649 292"/>
    </g>
    <g stroke="#456673" fill="#fffdf3" stroke-width="2">
      <path d="M138 148L153 145L174 240L159 243Z M405 176L420 180L393 278L378 274Z"/>
      <path d="M145 148L166 242M412 179L385 276" stroke-width="1.5" stroke-dasharray="5 4"/>
    </g>
    <path d="M608 176l5 23m24-28l5 23m23-28l5 23M694 149l11 22M594 285l-4-20m34 15l-4-20" stroke="#657574" stroke-width="6"/>
    <g transform="translate(181 410) rotate(-5)">
      <rect x="-49" y="-25" width="98" height="50" rx="25" fill="#fcf6e5" stroke="#8cae80"/>
      <rect x="-41" y="-18" width="82" height="36" rx="18" stroke="#b65c39" stroke-width="5" fill="#84b68b"/>
      <path d="M-24 -13H24V13H-24ZM0 -13V13" fill="none" stroke="white"/><circle r="6" stroke="white" fill="none"/>
    </g>"""]
    for i, centre in enumerate(QUARTIERS):
        carte.append(quartier(etats[100*i:100*i+100], centre))
    for x, y, angle in [(59,218,-13),(299,204,12),(524,251,-4),(714,210,-15),(749,246,165)]:
        carte.append(f"""<g transform="translate({x} {y}) rotate({angle})">
        <path d="M-12 -4H7L14 0L7 4H-12Z" stroke="#395965" fill="#fff9e7"/>
        <rect x="-6" y="-3" width="9" height="6" fill="#d86a3f"/></g>""")
    carte.append("""<g fill="#204554" font-weight="700" font-family="sans-serif" text-anchor="middle" font-size="15" letter-spacing="2">
        <text x="647" y="235">LE PORT</text><text x="345" y="415">LE STADE</text>
        <text x="453" y="30">LES PINS</text>
        <g transform="translate(749 65)"><text y="-22">N</text>
          <path d="M0 -16L-9 15L0 9L9 15Z"/><path d="M0 -14V8L7 13Z" fill="#fffaf0"/>
        </g></g></svg>""")
    return "".join(carte)


def graphique(ville, temoin):
    # La même échelle sert pour les 2 courbes.
    maximum = max(SEUIL, max(ville), max(temoin))
    haut = (maximum + 49) // 50 * 50

    def x(jour):
        return 46 + jour * 706 / (DUREE * TOURS)

    def y(valeur):
        return 174 - valeur * 144 / haut

    dessin = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 784 210" fill="#364f58" font-family="sans-serif" font-size="18">']
    for tour in range(TOURS + 1):
        a = x(tour * DUREE)
        dessin.append(f'<text x="{a}" y="201" text-anchor="middle">J{tour * DUREE}</text>')
    for valeur in sorted({0, SEUIL, haut, haut // 2}):
        if valeur != SEUIL and abs(y(valeur)-y(SEUIL)) < 18:
            continue
        b = y(valeur)
        couleur = "#b13d24" if valeur == SEUIL else "#ccd5d5"
        dessin.append(f'<path d="M46 {b}H752" stroke="{couleur}" stroke-dasharray="4 4"/><text x="38" y="{b+5}" text-anchor="end">{valeur}</text>')
    for serie, couleur, trait in [(temoin, "#596d7d", "6 6"), (ville, "#006c60", "none")]:
        points = " ".join(f"{x(j)},{y(v)}" for j, v in enumerate(serie))
        dessin.append(f'<polyline points="{points}" stroke="{couleur}" stroke-width="4" fill="none" stroke-dasharray="{trait}"/>')
        dessin.append(f'<circle cx="{x(len(serie)-1)}" cy="{y(serie[-1])}" r="5" fill="{couleur}"/>')
    return "".join(dessin) + "</svg>"
