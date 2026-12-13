# Villa des Luquettes — nouveau site

Site 100 % statique, fait pour **GitHub Pages** (dépôt `vdlwebsite`, domaine `villadesluquettes.com`).
Aucun serveur, aucun abonnement : GitHub héberge le site et met le calendrier à jour tout seul.

## 1. Mettre le nouveau site en ligne (une seule fois)

1. Sur github.com, ouvrir le dépôt **vdlwebsite**.
2. **Supprimer les anciens fichiers** du thème Jekyll : `_config.yml`, `_includes/`, `assets/`, `index.md`, `index_en.md`, `index_fr.md`, `galery.md`, `prix.md`, `README.md` (et `img/` si vous ne voulez plus garder les anciennes photos).
   **Garder le fichier `CNAME`** (il est aussi fourni dans le paquet, avec le même contenu).
3. Déposer **tout le contenu du paquet** à la racine du dépôt (bouton *Add file › Upload files*, glisser-déposer le contenu du dossier, y compris le dossier `.github`), puis *Commit changes*.
   - Astuce : si le dossier `.github` ne passe pas par glisser-déposer, utilisez GitHub Desktop, ou créez le fichier à la main avec *Add file › Create new file*, en le nommant `.github/workflows/calendrier.yml` et en y collant son contenu.
4. *Settings › Pages* : la source reste **Deploy from a branch › main / (root)**, le domaine personnalisé reste `villadesluquettes.com`, la case **Enforce HTTPS** est cochée.
5. Une ou deux minutes plus tard, le nouveau site est en ligne. En français : accueil (`/`), `/la-maison`, `/exterieurs`, `/la-region`, `/photos`, `/questions`. En anglais : `/index_en` (même adresse qu'avant, donc le référencement Google est conservé), `/en/house`, `/en/outdoors`, `/en/area`, `/en/photos`, `/en/faq`. L'ancienne adresse `/index_fr` renvoie vers la page d'accueil.

## 2. Brancher le calendrier (une seule fois)

Leboncoin ne partage pas son calendrier et n'accepte que celui d'Airbnb (ou d'Abritel). **Airbnb est donc le calendrier de référence** :

```
  Airbnb  ──►  Leboncoin   (Leboncoin lit le calendrier Airbnb)
    │
    └──────►  site         (GitHub lit le calendrier Airbnb toutes les 30 min)
```

1. **Airbnb** › Annonces › la villa › *Disponibilités* › *Synchronisation des calendriers* › **Exporter le calendrier** → copier le lien (il se termine par `.ics`).
2. **GitHub** › dépôt vdlwebsite › *Settings › Secrets and variables › Actions* › **New repository secret**
   - Name : `AIRBNB_ICAL_URL`
   - Secret : coller le lien Airbnb → *Add secret*.
   (Ce lien reste secret : il n'apparaît pas sur le site.)
3. **Leboncoin** › Mes annonces › *Calendrier* › *Paramètres de prix et disponibilités* › importer **ce même lien Airbnb** › *Importer le calendrier*.
4. **GitHub** › onglet *Actions* › « Synchro calendrier Airbnb » › **Run workflow** pour la première mise à jour. Vérifier qu'elle passe au vert.

## 3. Au quotidien : marquer des dates « réservé »

- **Réservation Airbnb** → rien à faire, tout se met à jour seul.
- **Réservation Leboncoin, en direct, ou dates perso** → **bloquer les dates dans l'appli Airbnb** (Calendrier › sélectionner les jours › *Bloquer les nuits*).
  Le site se met à jour en 30 minutes environ, et Leboncoin à sa prochaine synchronisation avec Airbnb (en général quelques heures).

C'est le seul geste à faire : un seul calendrier à tenir, celui d'Airbnb.

Option : pour bloquer des dates **sans passer par Airbnb**, modifier `calendrier/blocages-manuels.json` sur GitHub (icône crayon), par exemple :
```json
"dates": [ { "arrivee": "2027-07-03", "depart": "2027-07-10" } ]
```
Le jour de départ reste libre pour une nouvelle arrivée. Attention : ces dates-là apparaissent sur le site, mais pas sur Airbnb ni sur Leboncoin.

## 4. Modifier le site vous-même

Tout se fait sur github.com, dans le dépôt **vdlwebsite**. Après chaque modification, le site se met à jour **tout seul en 2 à 3 minutes** (onglet *Actions* › « Mise à jour du site » : la tâche doit passer au vert).

### Changer un texte

1. Ouvrez le dossier **`src/fr/`** (textes en français) ou **`src/en/`** (textes en anglais).
2. Cliquez sur le fichier de la page :

   | Page du site | Fichier français | Fichier anglais |
   |---|---|---|
   | Accueil | `src/fr/index.html` | `src/en/index.html` |
   | La maison, les chambres | `src/fr/la-maison.html` | `src/en/house.html` |
   | Extérieurs, jardin | `src/fr/exterieurs.html` | `src/en/outdoors.html` |
   | La région | `src/fr/la-region.html` | `src/en/area.html` |
   | Questions fréquentes | `src/fr/questions.html` | `src/en/faq.html` |
   | Menu et bas de page | `src/fr/_layout.html` | `src/en/_layout.html` |

3. Cliquez sur l'icône **crayon** (*Edit this file*). Avec *Ctrl + F*, cherchez la phrase à changer.
4. Modifiez **uniquement le texte** entre les balises. Ne touchez pas à ce qui est entre `< >` ni entre `{{ }}`.
   Exemple : dans `<p>Lit double 140 × 200.</p>`, ne changez que `Lit double 140 × 200.`
5. Cliquez sur **Commit changes**, puis encore sur **Commit changes**.
6. Pensez à faire la même modification dans la version anglaise.

Le haut de chaque fichier (bloc `<!--meta ... -->`) contient le titre et la description affichés dans Google : vous pouvez les modifier aussi, en gardant une ligne par réglage.

**Ne modifiez pas** les fichiers `.html` à la racine du dépôt (`index.html`, `la-maison.html`…) : ils sont recréés automatiquement à partir de `src/` et vos changements y seraient effacés.

### Remplacer ou ajouter une photo

1. Ouvrez le dossier **`photos/`** › *Add file* › **Upload files**, glissez la photo, puis *Commit changes*.
2. Prenez une photo **nette et grande** (1800 pixels de large ou plus, comme une photo de téléphone récent).
3. Pour **remplacer** une photo, donnez-lui le **même nom** que celle à remplacer :

   | Nom à donner | Photo remplacée |
   |---|---|
   | `terrasse-40m2.jpg` | grande photo d'accueil (terrasse) |
   | `villa-jardin-piscine.jpg` | petite photo d'accueil (la villa vue du jardin) |
   | `piscine.jpg` | piscine avec les transats |
   | `piscine-securisee.jpg` | piscine et sa barrière (page Extérieurs) |
   | `salon.jpg`, `salon-2.jpg` | salon |
   | `cuisine.jpg` | cuisine |
   | `chambre-1.jpg` … `chambre-7.jpg` | chambres (`chambre-5-2.jpg` : chambre 5 de la page La maison) |
   | `chalet-jardin.jpg` | chalet (chambre 4) |
   | `terrasse-20m2.jpg`, `salon-exterieur.jpg` | petite terrasse, salon d'été |
   | `bougainvilliers.jpg`, `coucher-soleil-campagne.jpg`, `vue-fenetre-oliviers.jpg` | jardin, coucher de soleil, vue |
   | `salle-d-eau-rdc.jpg`, `salle-d-eau-etage.jpg` | salles d'eau |

4. Pour **ajouter** une photo à la galerie, donnez-lui un nom qui la décrit, en minuscules avec des tirets : `terrasse-au-soleil.jpg` apparaîtra à la fin de la galerie avec la légende « Terrasse au soleil ».

Le site crée lui-même les différentes tailles de la photo, sans jamais l'agrandir. Une photo trop petite est signalée dans le détail de la tâche *Actions*.

### Ce qui demande de l'aide

Changer le téléphone ou l'e-mail (ils sont affichés en image, pour les protéger des robots), retirer une photo, ajouter une section ou une page : contactez la personne qui a fait le site.

## En cas de souci

- **La tâche « Mise à jour du site » est rouge** dans *Actions* : cliquez dessus pour lire le message. Le plus souvent, une balise `< >` ou `{{ }}` a été abîmée en modifiant un texte (annulez la modification depuis l'historique du fichier), ou un numéro de téléphone / une adresse e-mail a été écrit en texte : le site le refuse, pour vous protéger du spam.
- **Le calendrier du site affiche « en cours de synchronisation »** : le secret `AIRBNB_ICAL_URL` n'est pas posé, ou la tâche n'a pas encore tourné (onglet *Actions*).
- **Une tâche est rouge dans *Actions*** : Airbnb n'a pas répondu. Le site garde alors les dernières dates connues (il ne libère jamais des dates par erreur) et GitHub vous prévient par e-mail. Si ça dure, ré-exportez le lien depuis Airbnb et remplacez le secret.
- **Erreur « Permission denied » au moment de publier** : *Settings › Actions › General › Workflow permissions* › cocher **Read and write permissions**.
- **Des mois entiers apparaissent réservés au-delà d'une certaine date** : c'est la fenêtre de réservation réglée dans Airbnb (par exemple, réservations ouvertes 12 mois à l'avance). Il suffit de l'allonger dans Airbnb.

## Pour le webmaster

- Les pages `.html` sont **générées** : on modifie les fichiers de `src/fr/` et `src/en/`. Sur GitHub, le workflow « Mise à jour du site » (`.github/workflows/site.yml`) relance `scripts/photos.py` puis `src/build.py` à chaque modification de `src/` ou `photos/`. En local : `python scripts/photos.py` puis `python src/build.py` (Pillow requis). Penser à reporter chaque modification dans les deux langues.
  - `_layout.html` : en-tête, menu et pied de page communs à toutes les pages d'une langue.
  - `_cta.html`, `_kikou.html` : blocs réutilisés (bandeau de fin de page, carte du guide Kikouchou).
  - `_villa.json` : fiche Google de la location (page d'accueil).
  - Chaque page commence par un bloc `<!--meta ... -->` (titre, description, adresse, version dans l'autre langue).
  - Le script remplit les `srcset` et les dimensions des images, génère la galerie, la FAQ pour Google et le `sitemap.xml`.
- **Coordonnées** : le téléphone et l'e-mail sont affichés **uniquement en image** (`img/contact/`), pour éviter les robots qui aspirent les numéros. Ne jamais les écrire en texte dans les pages : le script refuse de générer une page qui contient un numéro, une adresse e-mail, un lien `tel:` ou `mailto:`.
- Photos : `img/*.webp` en 600, 1000 et 1800 px.
- Synchro : `scripts/sync-calendrier.mjs` (Node 20, sans dépendance) écrit `calendrier/disponibilites.json`, que lit `app.js`.
