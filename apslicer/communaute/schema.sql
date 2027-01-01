-- APslicer : base de la communauté (Cloudflare D1, offre gratuite). Aucune adresse mail, aucune adresse IP en clair.
CREATE TABLE IF NOT EXISTS config (cle TEXT PRIMARY KEY, valeur TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS comptes (num INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, pseudo TEXT NOT NULL UNIQUE COLLATE NOCASE,
  sel TEXT, verif TEXT, secours TEXT, double_cle TEXT, double_pas INTEGER NOT NULL DEFAULT 0, role TEXT NOT NULL DEFAULT 'membre', bio TEXT NOT NULL DEFAULT '',
  photo TEXT, banniere TEXT, couleur TEXT, invitations TEXT NOT NULL DEFAULT 'tous', banni INTEGER NOT NULL DEFAULT 0, cree INTEGER NOT NULL,
  droits TEXT NOT NULL DEFAULT '', sanction TEXT NOT NULL DEFAULT '', protege INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS sessions (jeton TEXT PRIMARY KEY, compte TEXT NOT NULL, cree INTEGER NOT NULL, expire INTEGER NOT NULL,
  pays TEXT NOT NULL DEFAULT '', sur INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS i_sessions ON sessions (compte);
CREATE TABLE IF NOT EXISTS identites (fournisseur TEXT NOT NULL, ident TEXT NOT NULL, compte TEXT NOT NULL, PRIMARY KEY (fournisseur, ident));
-- empreinte visuelle des photos, en 4 morceaux : reconnaît une photo reprise à quelqu'un d'autre
CREATE TABLE IF NOT EXISTS traces (bande TEXT NOT NULL, partage TEXT NOT NULL, compte TEXT NOT NULL, trace TEXT NOT NULL, PRIMARY KEY (bande, partage)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS i_traces ON traces (partage);
CREATE TABLE IF NOT EXISTS medias (id TEXT PRIMARY KEY, compte TEXT NOT NULL, genre TEXT NOT NULL, mime TEXT NOT NULL, taille INTEGER NOT NULL,
  usage TEXT NOT NULL DEFAULT '', cree INTEGER NOT NULL, avis TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS i_medias ON medias (usage, cree);
CREATE INDEX IF NOT EXISTS i_medias_c ON medias (compte, cree);
CREATE TABLE IF NOT EXISTS partages (num INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, compte TEXT NOT NULL, genre TEXT NOT NULL, titre TEXT NOT NULL,
  texte TEXT NOT NULL DEFAULT '', imprimante TEXT NOT NULL DEFAULT '', filament TEXT NOT NULL DEFAULT '', quoi TEXT NOT NULL DEFAULT '',
  modifiee INTEGER NOT NULL DEFAULT 0, modifs TEXT NOT NULL DEFAULT '', reglages TEXT, photo TEXT, video TEXT,
  etat TEXT NOT NULL DEFAULT 'attente', verifie INTEGER NOT NULL DEFAULT 0, motif TEXT NOT NULL DEFAULT '', aimes INTEGER NOT NULL DEFAULT 0,
  confirmes INTEGER NOT NULL DEFAULT 0, reponses INTEGER NOT NULL DEFAULT 0, cree INTEGER NOT NULL, revu INTEGER NOT NULL DEFAULT 0, resume TEXT NOT NULL DEFAULT '', logiciel TEXT NOT NULL DEFAULT '', extra TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS i_partages ON partages (etat, cree);
CREATE INDEX IF NOT EXISTS i_partages_c ON partages (compte, cree);
CREATE TABLE IF NOT EXISTS reponses (id TEXT PRIMARY KEY, partage TEXT NOT NULL, compte TEXT NOT NULL, texte TEXT NOT NULL, aimes INTEGER NOT NULL DEFAULT 0,
  etat TEXT NOT NULL DEFAULT 'visible', cree INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS i_reponses ON reponses (partage, cree);
CREATE INDEX IF NOT EXISTS i_reponses_c ON reponses (compte);
-- genre : aime, confirme, favori (cible = partage), aime_reponse, favori_profil
CREATE TABLE IF NOT EXISTS marques (compte TEXT NOT NULL, genre TEXT NOT NULL, cible TEXT NOT NULL, cree INTEGER NOT NULL, PRIMARY KEY (compte, genre, cible));
CREATE INDEX IF NOT EXISTS i_marques ON marques (cible, genre);
CREATE TABLE IF NOT EXISTS suivis (compte TEXT NOT NULL, suivi TEXT NOT NULL, cree INTEGER NOT NULL, PRIMARY KEY (compte, suivi));
CREATE INDEX IF NOT EXISTS i_suivis ON suivis (suivi);
CREATE TABLE IF NOT EXISTS blocages (compte TEXT NOT NULL, bloque TEXT NOT NULL, PRIMARY KEY (compte, bloque));
CREATE INDEX IF NOT EXISTS i_blocages ON blocages (bloque);
CREATE TABLE IF NOT EXISTS collections (id TEXT PRIMARY KEY, compte TEXT NOT NULL, nom TEXT NOT NULL, publique INTEGER NOT NULL DEFAULT 0, cree INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS i_collections ON collections (compte);
CREATE TABLE IF NOT EXISTS rangements (collection TEXT NOT NULL, partage TEXT NOT NULL, cree INTEGER NOT NULL, PRIMARY KEY (collection, partage));
-- amis : a < b ; demandeur = celui qui a demandé
CREATE TABLE IF NOT EXISTS amis (a TEXT NOT NULL, b TEXT NOT NULL, demandeur TEXT NOT NULL, accepte INTEGER NOT NULL DEFAULT 0, cree INTEGER NOT NULL, PRIMARY KEY (a, b));
CREATE INDEX IF NOT EXISTS i_amis ON amis (b);
CREATE TABLE IF NOT EXISTS groupes (num INTEGER PRIMARY KEY, id TEXT NOT NULL UNIQUE, nom TEXT NOT NULL, texte TEXT NOT NULL DEFAULT '', photo TEXT,
  public INTEGER NOT NULL DEFAULT 0, ecrire TEXT NOT NULL DEFAULT 'tous', cree INTEGER NOT NULL, interdits TEXT NOT NULL DEFAULT '');
-- role : fondateur, admin, modo, membre, invite, demande, banni
CREATE TABLE IF NOT EXISTS membres (groupe TEXT NOT NULL, compte TEXT NOT NULL, role TEXT NOT NULL, cree INTEGER NOT NULL, PRIMARY KEY (groupe, compte));
CREATE INDEX IF NOT EXISTS i_membres ON membres (compte);
-- fil : « d:<a>:<b> » à deux, « g:<groupe> » en groupe
CREATE TABLE IF NOT EXISTS messages (num INTEGER PRIMARY KEY AUTOINCREMENT, fil TEXT NOT NULL, compte TEXT NOT NULL, texte TEXT NOT NULL, photo TEXT,
  modifie INTEGER NOT NULL DEFAULT 0, efface INTEGER NOT NULL DEFAULT 0, cree INTEGER NOT NULL, fichier TEXT, fichier_nom TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS i_messages ON messages (fil, num);
CREATE INDEX IF NOT EXISTS i_messages_c ON messages (compte);
CREATE TABLE IF NOT EXISTS lus (compte TEXT NOT NULL, fil TEXT NOT NULL, num INTEGER NOT NULL, PRIMARY KEY (compte, fil));
CREATE TABLE IF NOT EXISTS notifs (num INTEGER PRIMARY KEY, compte TEXT NOT NULL, genre TEXT NOT NULL, de TEXT, cible TEXT, cree INTEGER NOT NULL, lu INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS i_notifs ON notifs (compte, num);
CREATE TABLE IF NOT EXISTS signalements (id TEXT PRIMARY KEY, auteur TEXT NOT NULL, genre TEXT NOT NULL, cible TEXT NOT NULL, vise TEXT, raison TEXT NOT NULL,
  extrait TEXT NOT NULL DEFAULT '', etat TEXT NOT NULL DEFAULT 'ouvert', cree INTEGER NOT NULL, UNIQUE (auteur, genre, cible));
CREATE INDEX IF NOT EXISTS i_signalements ON signalements (etat, cree);
-- qui a fait quoi : avertir, suspendre, bannir, lever, droits, retirer, supprimer, groupe (auteur vide = le robot)
CREATE TABLE IF NOT EXISTS journal (num INTEGER PRIMARY KEY, auteur TEXT NOT NULL, action TEXT NOT NULL, vise TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '', cree INTEGER NOT NULL);
-- connexion par un autre compte, en cours (dix minutes au plus)
CREATE TABLE IF NOT EXISTS attentes (id TEXT PRIMARY KEY, fournisseur TEXT NOT NULL, retour TEXT NOT NULL, ident TEXT, expire INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS limites (cle TEXT PRIMARY KEY, n INTEGER NOT NULL, expire INTEGER NOT NULL);
-- recherche : seulement ce qui est public
CREATE VIRTUAL TABLE IF NOT EXISTS r_partages USING fts5 (titre, texte, tokenize = 'unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE IF NOT EXISTS r_comptes USING fts5 (titre, texte, tokenize = 'unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE IF NOT EXISTS r_groupes USING fts5 (titre, texte, tokenize = 'unicode61 remove_diacritics 2');
CREATE TABLE IF NOT EXISTS mots (mot TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS mots_tri (tri TEXT NOT NULL, mot TEXT NOT NULL, PRIMARY KEY (tri, mot)) WITHOUT ROWID;
INSERT OR IGNORE INTO config VALUES ('etat', 'fermee'), ('validation', 'non');
-- d'où le compte s'est déjà connecté (pays et système seulement) : prévient la personne quand c'est nouveau
CREATE TABLE IF NOT EXISTS lieux (compte TEXT NOT NULL, pays TEXT NOT NULL, appareil TEXT NOT NULL, vu INTEGER NOT NULL, PRIMARY KEY (compte, pays, appareil)) WITHOUT ROWID;
-- sites cités par les gens : bon ou mal, revus tous les deux jours
CREATE TABLE IF NOT EXISTS sites (hote TEXT PRIMARY KEY, etat TEXT NOT NULL, vu INTEGER NOT NULL) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS i_medias_avis ON medias (cree) WHERE avis = '';
