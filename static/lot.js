const $ = (id) => document.getElementById(id);
let RAPPORT = null;
let FILTRE = "Tous";

// ----- choix du fichier -----
$("fichier").addEventListener("change", () => {
  const f = $("fichier").files[0];
  $("nom-fichier").textContent = f ? "✅ " + f.name : ".csv, .xlsx ou .txt";
});
const depot = $("depot");
["dragover", "dragenter"].forEach((e) => depot.addEventListener(e, (ev) => { ev.preventDefault(); depot.classList.add("survol"); }));
["dragleave", "drop"].forEach((e) => depot.addEventListener(e, () => depot.classList.remove("survol")));
depot.addEventListener("drop", (ev) => {
  ev.preventDefault();
  if (ev.dataTransfer.files.length) {
    $("fichier").files = ev.dataTransfer.files;
    $("fichier").dispatchEvent(new Event("change"));
  }
});

// ----- analyse -----
$("lot-analyser").onclick = async () => {
  $("lot-erreur").hidden = true;
  const donnees = new FormData();
  const f = $("fichier").files[0];
  if (f) donnees.append("fichier", f);
  donnees.append("texte", $("lot-texte").value);
  $("lot-analyser").disabled = true;
  $("lot-analyser").textContent = "Analyse en cours…";
  try {
    const rep = await fetch("/api/lot", { method: "POST", body: donnees });
    const data = await rep.json();
    if (!rep.ok) throw new Error(data.erreur || "Erreur du serveur");
    RAPPORT = data;
    FILTRE = "Tous";
    afficher();
  } catch (e) {
    $("lot-erreur").textContent = e.message;
    $("lot-erreur").hidden = false;
  } finally {
    $("lot-analyser").disabled = false;
    $("lot-analyser").textContent = "Analyser le lot";
  }
};

function couleur(cat) { return (CATEGORIES[cat] || {}).couleur || "#FFB347"; }
function emoji(cat) { return (CATEGORIES[cat] || {}).emoji || ""; }
function creer(tag, classe, texte) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  if (texte !== undefined) el.textContent = texte;
  return el;
}

function afficher() {
  const r = RAPPORT;
  $("lot-resultat").hidden = false;

  // chiffres clés
  const kpis = $("kpis");
  kpis.innerHTML = "";
  [[r.total, "e-mails analysés", ""],
   [r.resume["Urgence"].nombre, "urgences à traiter en premier", "alerte-kpi"],
   [r.a_verifier, "à vérifier (confiance faible)", ""],
   [r.confiance_moyenne + " %", "confiance moyenne", ""]].forEach(([v, t, c]) => {
    const k = creer("div", "kpi " + c);
    k.append(creer("b", "", v), creer("span", "", t));
    kpis.appendChild(k);
  });
  if (r.tronque) {
    const avert = creer("p", "alerte", "⚠️ Seuls les " + r.total + " premiers e-mails ont été analysés.");
    kpis.after(avert);
    setTimeout(() => avert.remove(), 8000);
  }

  // répartition
  const rep = $("repartition");
  rep.innerHTML = "";
  ORDRE.forEach((cat) => {
    const { nombre, pourcentage } = r.resume[cat];
    const ligne = creer("div", "barre-ligne");
    ligne.style.setProperty("--c", couleur(cat));
    ligne.style.gridTemplateColumns = "210px 1fr 110px";
    const jauge = creer("div", "jauge");
    const rempli = creer("div");
    rempli.style.width = "0%";
    jauge.appendChild(rempli);
    ligne.append(creer("span", "", emoji(cat) + " " + cat), jauge,
                 creer("b", "", nombre + " (" + String(pourcentage).replace(".", ",") + " %)"));
    rep.appendChild(ligne);
    requestAnimationFrame(() => { rempli.style.width = pourcentage + "%"; });
  });

  // filtres = tri par bloc
  const filtres = $("filtres");
  filtres.innerHTML = "";
  [["Tous", r.total], ...ORDRE.map((c) => [c, r.resume[c].nombre])].forEach(([nom, n]) => {
    const b = creer("button", "filtre" + (nom === FILTRE ? " actif" : ""),
                    (nom === "Tous" ? "Tous" : emoji(nom) + " " + nom) + " (" + n + ")");
    b.type = "button";
    if (nom !== "Tous") b.style.setProperty("--c", couleur(nom));
    b.onclick = () => { FILTRE = nom; afficher(); };
    filtres.appendChild(b);
  });

  // tableau
  const corps = document.querySelector("#tableau tbody");
  corps.innerHTML = "";
  lignesVisibles().forEach((l) => {
    const tr = document.createElement("tr");
    const tdCat = creer("td");
    const et = creer("span", "etiquette", emoji(l.categorie) + " " + l.categorie);
    et.style.setProperty("--c", couleur(l.categorie));
    tdCat.appendChild(et);
    const tdTexte = creer("td", "texte court", l.email);
    tdTexte.title = "Clique pour afficher tout le message";
    tdTexte.onclick = () => tdTexte.classList.toggle("court");
    const tdConf = creer("td", "", String(l.confiance).replace(".", ",") + " %");
    if (l.a_verifier) tdConf.appendChild(creer("span", "verif", "⚠️ à vérifier"));
    tr.append(creer("td", "", l.n), tdCat, tdConf, tdTexte);
    corps.appendChild(tr);
  });
}

function lignesVisibles() {
  return FILTRE === "Tous" ? RAPPORT.lignes : RAPPORT.lignes.filter((l) => l.categorie === FILTRE);
}

// ----- export CSV (ouvrable dans Excel français : séparateur ;) -----
function telecharger(lignes, nom) {
  const q = (v) => '"' + String(v).replace(/"/g, '""').replace(/\r?\n/g, " ") + '"';
  const entete = ["n", "categorie", "confiance_pct", "a_verifier", "raison", "email"];
  const corps = lignes.map((l) => [l.n, l.categorie, String(l.confiance).replace(".", ","),
    l.a_verifier ? "oui" : "non", l.raison, l.email].map(q).join(";"));
  const contenu = "\ufeff" + [entete.map(q).join(";"), ...corps].join("\r\n");
  const lien = document.createElement("a");
  lien.href = URL.createObjectURL(new Blob([contenu], { type: "text/csv;charset=utf-8" }));
  lien.download = nom;
  lien.click();
  URL.revokeObjectURL(lien.href);
}
$("export-tout").onclick = () => telecharger(RAPPORT.lignes, "emails_tries.csv");
$("export-bloc").onclick = () =>
  telecharger(lignesVisibles(), "emails_" + FILTRE.toLowerCase().replace(/[^a-z0-9]+/g, "_") + ".csv");
