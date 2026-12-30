// Refait dans le navigateur les calculs de village.py, avec les mêmes noms de fonctions.
// tests.py compare les 2 programmes. Les réglages viennent de Python, dans R.
function creerMoteur(R) {
  const { carte, lieux, etals, etalsRepartis, maisons, population, pas: PAS, duree, visites, arret } = R;
  const L = carte[0].length, H = carte.length;
  const [PREMIER_CAS, DEPART, ACHATS, CONTAGION] = [1, 2, 3, 4];
  const cle = ([x, y]) => y * L + x; // Une case devient un seul nombre.
  const signe = c => carte[Math.floor(c / L)][c % L];
  const [E, ER, M] = [etals.map(cle), etalsRepartis.map(cle), maisons.map(cle)];

  function tirage(...nombres) {
    let h = 2166136261;
    for (const n of nombres) {
      h = Math.imul(h ^ n, 16777619) >>> 0;
      h = (h ^ (h >>> 15)) >>> 0;
    }
    h = Math.imul(h, 2246822507) >>> 0;
    h = (h ^ (h >>> 13)) >>> 0;
    h = Math.imul(h, 3266489909) >>> 0;
    h = (h ^ (h >>> 16)) >>> 0;
    return h % 10000;
  }

  const maison = h => M[h % M.length];
  const praticable = (x, y, pont) => x >= 0 && x < L && y >= 0 && y < H &&
    carte[y][x] in lieux && (pont || carte[y][x] !== "=");

  const connus = new Map();
  function chemin(depart, arrivee, pont) {
    const k = `${depart},${arrivee},${pont}`;
    if (!connus.has(k)) {
      const origine = new Map([[depart, null]]), file = [depart];
      for (const c of file) {
        const x = c % L, y = Math.floor(c / L);
        for (const [a, b] of [[x, y - 1], [x + 1, y], [x, y + 1], [x - 1, y]]) {
          const v = b * L + a;
          if (praticable(a, b, pont) && !origine.has(v)) { origine.set(v, c); file.push(v); }
        }
      }
      let trajet = null;
      if (origine.has(arrivee)) {
        trajet = [];
        for (let c = arrivee; c !== depart; c = origine.get(c)) trajet.push(c);
        trajet.reverse();
      }
      connus.set(k, trajet);
    }
    return connus.get(k);
  }

  function etalsDuJour(h, jour, graine, plan) {
    const quai = [3, 4, 5], place = [0, 1, 2];
    const preferences = !plan.reparti ? [[0, 1, 2, 3, 4, 5]] : h % 2 === 0 ? [quai, place] : [place, quai];
    const cases = plan.reparti ? ER : E;
    for (const groupe of preferences) {
      if (chemin(maison(h), cases[groupe[0]], plan.pont) !== null) {
        return groupe.map(e => [tirage(graine, jour, ACHATS, h, e), e])
          .sort((a, b) => a[0] - b[0] || a[1] - b[1]).slice(0, visites).map(t => cases[t[1]]);
      }
    }
    return [];
  }

  function trajetDuJour(h, jour, graine, plan) {
    let ici = maison(h);
    const trajet = Array(1 + tirage(graine, jour, DEPART, h) % 20).fill(ici);
    const achats = etalsDuJour(h, jour, graine, plan);
    for (const etal of achats) {
      trajet.push(...chemin(ici, etal, plan.pont), ...Array(arret).fill(etal));
      ici = etal;
    }
    if (achats.length) trajet.push(...chemin(ici, maison(h), plan.pont));
    while (trajet.length < PAS + 1) trajet.push(maison(h));
    return trajet;
  }

  function rencontres(trajets) {
    const contacts = new Map();
    const noter = (a, b, pas, c) => {
      const k = Math.min(a, b) * 1000 + Math.max(a, b);
      if (!contacts.has(k)) contacts.set(k, { a: Math.min(a, b), b: Math.max(a, b), pas, lieu: c, fois: 0 });
      contacts.get(k).fois++;
    };
    for (let pas = 0; pas < trajets[0].length; pas++) {
      const presents = new Map();
      trajets.forEach((t, h) => {
        const la = presents.get(t[pas]);
        if (la) { for (const autre of la) noter(autre, h, pas, t[pas]); la.push(h); }
        else presents.set(t[pas], [h]);
      });
      if (pas > 0) trajets.forEach((t, h) => {
        const avant = t[pas - 1], c = t[pas];
        if (avant !== c) for (const autre of presents.get(avant) || [])
          if (autre > h && trajets[autre][pas - 1] === c) noter(h, autre, pas, c);
      });
    }
    return [...contacts.values()];
  }

  function contagion(etats, contacts, jour, graine, proba) {
    const nouveaux = new Set();
    for (const { a, b } of contacts)
      for (const [source, cible] of [[a, b], [b, a]])
        if (etats[source] > 0 && etats[cible] === 0 && tirage(graine, jour, CONTAGION, a, b) < proba * 100)
          nouveaux.add(cible);
    return nouveaux;
  }

  const soir = (etats, nouveaux) => etats.map((e, h) =>
    nouveaux.has(h) ? duree : e === 1 ? -1 : e > 1 ? e - 1 : e);

  function premierMatin(graine) {
    const etats = Array(population).fill(0);
    etats[tirage(graine, PREMIER_CAS) % population] = duree;
    return etats;
  }

  function journee(etats, jour, graine, plan, proba) {
    const trajets = etats.map((_, h) => trajetDuJour(h, jour, graine, plan));
    const contacts = rencontres(trajets);
    const nouveaux = contagion(etats, contacts, jour, graine, proba);
    return { trajets, contacts, nouveaux, etats: soir(etats, nouveaux) };
  }

  function bilan(r) {
    const parLieu = Object.fromEntries(Object.values(lieux).map(n => [n, 0]));
    for (const c of r.contacts) parLieu[lieux[signe(c.lieu)]]++;
    const passes = signes => r.trajets.filter(t => t.some(c => signes.includes(signe(c)))).length;
    return { lieux: parLieu, total: r.contacts.length, pont: passes("="), marche: passes("PQ"), nouveaux: r.nouveaux.size };
  }

  function partie(graine, plan, proba, jours) {
    let etats = premierMatin(graine);
    const journal = [];
    for (let jour = 1; jour <= jours; jour++) {
      journal.push(journee(etats, jour, graine, plan, proba));
      etats = journal[jour - 1].etats;
    }
    return journal;
  }

  return { L, H, tirage, maison, signe, premierMatin, journee, bilan, partie, nomLieu: c => lieux[signe(c)] };
}
if (typeof module !== "undefined") module.exports = creerMoteur;
