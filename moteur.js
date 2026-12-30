function creerMoteur(R) {
  const { sols, pas: PAS, visites, arret } = R;
  const [PREMIERS, DEPART, ACHATS, CONTAGION, REPOS, MORT] = [1, 2, 3, 4, 5, 6];
  const LIEUX = {};
  for (const [nom, l] of Object.entries(R.lieux)) {
    const L = l.carte[0].length, numero = ([x, y]) => y * L + x;
    LIEUX[nom] = { ...l, L, H: l.carte.length, etals: l.etals.map(numero), repartis: l.etals_repartis.map(numero), maisons: l.maisons.map(numero) };
  }

  const memoire = f => {
    const connus = new Map();
    return (...args) => {
      const cle = args.join();
      if (!connus.has(cle)) connus.set(cle, f(...args));
      return connus.get(cle);
    };
  };

  function r0(virus, k, kMort = 0) {
    const beta = virus.beta / 100, s = virus.S / 100, m = virus.M / 100;
    const vivant = beta * k * (virus.P + (virus.D - virus.P) * (1 - s));
    return vivant + m * beta * kMort * virus.J;
  }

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

  const maison = (lieu, h) => LIEUX[lieu].maisons[h % LIEUX[lieu].maisons.length];
  const praticable = ({ carte, L, H }, x, y, pont) =>
    x >= 0 && x < L && y >= 0 && y < H && carte[y][x] in sols && (pont || carte[y][x] !== "=");

  const chemin = memoire((lieu, depart, arrivee, pont) => {
    const l = LIEUX[lieu], origine = new Map([[depart, null]]), file = [depart];
    for (const c of file) {
      const x = c % l.L, y = Math.floor(c / l.L);
      for (const [a, b] of [[x, y - 1], [x + 1, y], [x, y + 1], [x - 1, y]]) {
        const v = b * l.L + a;
        if (praticable(l, a, b, pont) && !origine.has(v)) { origine.set(v, c); file.push(v); }
      }
    }
    if (!origine.has(arrivee)) return null;
    const trajet = [];
    for (let c = arrivee; c !== depart; c = origine.get(c)) trajet.push(c);
    return trajet.reverse();
  });

  function etalsDuJour(lieu, h, jour, reparti, pont) {
    const { etals, repartis, L } = LIEUX[lieu], place = repartis.slice(0, 3), quai = repartis.slice(3);
    const groupes = !reparti ? [etals] : h % 2 === 0 ? [quai, place] : [place, quai];
    for (const groupe of groupes) {
      if (chemin(lieu, maison(lieu, h), groupe[0], pont) === null) continue;
      return groupe.map(c => [tirage(jour, ACHATS, h, c % L, Math.floor(c / L)), c])
        .sort((a, b) => a[0] - b[0]).slice(0, visites).map(t => t[1]);
    }
    return [];
  }

  function trajetDuJour(lieu, h, jour, reparti, pont) {
    const chezLui = maison(lieu, h);
    let ici = chezLui;
    const trajet = Array(1 + tirage(jour, DEPART, h) % 20).fill(ici);
    for (const etal of etalsDuJour(lieu, h, jour, reparti, pont)) {
      trajet.push(...chemin(lieu, ici, etal, pont), ...Array(arret).fill(etal));
      ici = etal;
    }
    if (ici !== chezLui) trajet.push(...chemin(lieu, ici, chezLui, pont));
    while (trajet.length < PAS + 1) trajet.push(chezLui);
    return trajet;
  }

  const trajets = memoire((lieu, jour, reparti, pont) =>
    Array.from({ length: LIEUX[lieu].population }, (_, h) => trajetDuJour(lieu, h, jour, reparti, pont)));

  const croisements = memoire((lieu, jour, reparti, pont) => {
    const tous = trajets(lieu, jour, reparti, pont), paires = new Map();
    const noter = (a, b, pas) => { const cle = a * 1000 + b; if (!paires.has(cle)) paires.set(cle, [a, b, pas]); };
    for (let pas = 0; pas <= PAS; pas++) {
      const presents = new Map();
      tous.forEach((t, h) => {
        const la = presents.get(t[pas]);
        if (la) { for (const autre of la) noter(autre, h, pas); la.push(h); } else presents.set(t[pas], [h]);
      });
      if (pas > 0) tous.forEach((t, h) => {
        for (const autre of presents.get(t[pas - 1]) || [])
          if (autre > h && tous[autre][pas - 1] === t[pas]) noter(h, autre, pas);
      });
    }
    return [...paires.values()];
  });

  function etat(jours, h, virus, hasard) {
    const debut = virus.I - virus.P;
    if (jours < 0) return "sain";
    if (jours < debut) return "incubation";
    if (jours < virus.I) return "contagieux";
    if (jours < debut + virus.D) return "malade";
    return tirage(hasard, MORT, h) < virus.M * 100 ? "mort" : "guéri";
  }

  function transmet(jours, h, virus, hasard) {
    const situation = etat(jours, h, virus, hasard);
    return situation === "contagieux" || situation === "malade" ||
      (situation === "mort" && jours < virus.I - virus.P + virus.D + virus.J);
  }

  function resteChezLui(jours, h, virus, hasard, jour) {
    const situation = etat(jours, h, virus, hasard);
    if (situation === "malade") return tirage(hasard, jour, REPOS, h) < virus.S * 100;
    return situation === "mort";
  }

  function premierMatin(lieu, virus, hasard) {
    const { population, premiers } = LIEUX[lieu];
    const ordre = Array.from({ length: population }, (_, h) => [tirage(hasard, PREMIERS, h), h]).sort((a, b) => a[0] - b[0]);
    const infectes = new Set(ordre.slice(0, premiers).map(t => t[1]));
    return Array.from({ length: population }, (_, h) => infectes.has(h) ? virus.I - virus.P : -1);
  }

  function journee(lieu, virus, k, matin, jour, hasard, reparti, pont) {
    const chezEux = new Set(), sources = new Set(), nouveaux = new Map();
    matin.forEach((j, h) => {
      if (resteChezLui(j, h, virus, hasard, jour)) chezEux.add(h);
      if (transmet(j, h, virus, hasard)) sources.add(h);
    });
    const seuil = virus.beta * 100 * k / LIEUX[lieu].croisements;
    let total = 0;
    for (const [a, b, pas] of croisements(lieu, jour, reparti, pont)) {
      if ((chezEux.has(a) || chezEux.has(b)) && maison(lieu, a) !== maison(lieu, b)) continue;
      total++;
      for (const [source, cible] of [[a, b], [b, a]])
        if (sources.has(source) && matin[cible] < 0 && tirage(hasard, jour, CONTAGION, a, b) < seuil)
          nouveaux.set(cible, Math.min(pas, nouveaux.get(cible) ?? PAS));
    }
    const soir = matin.map((j, h) => nouveaux.has(h) ? 0 : j >= 0 ? j + 1 : -1);
    return { matin, soir, nouveaux, chezEux, croisements: total };
  }

  function partie(lieu, virus, k, jours, hasard, reparti, pont) {
    let matin = premierMatin(lieu, virus, hasard);
    const journal = [];
    for (let jour = 1; jour <= jours; jour++) {
      journal.push(journee(lieu, virus, k, matin, jour, hasard, reparti, pont));
      matin = journal[jour - 1].soir;
    }
    return journal;
  }

  function bilan(lieu, virus, journal, hasard) {
    const { population } = LIEUX[lieu], soir = journal.at(-1).soir;
    return {
      infectes: Math.floor(100 * soir.filter(j => j >= 0).length / population + 0.5),
      morts: soir.filter((j, h) => etat(j, h, virus, hasard) === "mort").length,
      croisements: Math.floor(2 * journal.reduce((n, j) => n + j.croisements, 0) / population / journal.length + 0.5),
    };
  }

  return { LIEUX, r0, tirage, maison, trajets, etat, partie, bilan };
}
if (typeof module !== "undefined") module.exports = creerMoteur;
