# Description de l'interface du logiciel

Ce document forme un cahier des charges minimal de l'interface : c'est-à-dire que celle-ci doit au moins contenir ces fonctionnalités, entre autres.

## Structure du logiciel

### Page d'accueil

- À l'ouverture du logiciel : Présenter rapidement le logiciel avec des illustrations
- Annoncer les principales limites du logiciel : fait de son mieux même sans caractérisation ; faire la différence entre caractérisation et calibration
- Dire qu'il ne remplace pas un dispositif médical
- Avertissement succession rapide d'images et motifs contrastés
- Consignes : préchauffage, lunettes, luminosité fixée, night mode, true tone, etc.
- Données stockées en local

### Page principale

On dessine la chaîne de dépendance,
Profil écran -> Couleur de référence -> Profil utilisateur -> Session
et on donne l'explication de ce qui est comparable.

La page principale est toujours ouverte, même pendant une session active dans une autre fenêtre : on peut librement interagir avec deux objets distincts qu'on nomme ListesP et DonnéesP dans le présent document (P voulant dire "principal"). Si une autre fenêtre du logiciel est ouverte : la consultation des données est possible mais toutes les actions sont grisées sur la page principale.

Quelque part dans la page principale doit apparaître un bouton "rafraichir" pour réactualiser l'affichage de toutes les données, stockées en local dans un dossier.

#### ListesP

ListesP permet de naviguer dans l'arborescence des données. D'abord, elle liste tous les profils écrans. En cliquant sur la ligne d'un profil d'écran, ListesP déroule juste en dessous la sous-liste des couleurs de référence associées, y compris si la liste est vide. De même, on peut dérouler les sous-sous-listes des profils utilisateur et les sous-sous-sous-listes des sessions. On enroule une sous-liste en recliquant sur l'élément.

Dans ListesP, à côté du nom de chaque élément d'une liste, sauf les sessions, il y a indiqué le nombre d'éléments dans sa sous-liste ainsi que le nombre total de sessions au fond de la chaîne. Les profils utilisateur n'affichent que le nombre de sessions.

Dans ListesP, une ligne + à la fin de chaque liste déroulée (par convention, la liste des profils écrans est toujours déroulée) permet de créer un nouvel élément dans cette liste avec les paramètres par défaut, des métadonnées, et un nom qui suit la logique `ecran1`, `ecran2`, etc. dès que le nom n'est pas déjà utilisé dans le logiciel : on prend le plus petit numéro libre. Idem pour `couleur1`, `utilisateur1` et `session1`. Les caractères utilisés doivent être des caractères autorisés pour les noms de fichiers : on va forcer les caractères alphanumériques et quelques caractères spéciaux. Ensuite, la page principale se rafraichit.

#### DonnéesP

DonnéesP permet d'interagir avec les données.

Dans ListesP, quand on crée ou qu'on clique sur un élément, DonnéesP se remplit des informations relatives à cet élément avec une description très brève des distributions des paramètres sous le format `mediane -(mediane-q5)/+(q95-mediane)` ou `mediane ÷(med/q5)/×(q95/med)`, [précision décimale à décider], quitte à écrire 0 quand ce sont des paramètres sans incertitudes, ou extrêmement proches d'être sans incertitudes. Prendre une convention cohérente s'il y a une division par 0.

Dans DonnéesP on peut cliquer sur un bouton "Éditer" qui ouvre une nouvelle fenêtre, flottante, qu'on appelle ModificationP et qui sert à modifier les valeurs modifiables et/ou le nom.
- Dans ModificationP, il y a un bouton "Confirmer". Si l'utilisateur clique dessus, le programme détecte si les modifications sont possibles (nom disponible et valeurs dans le domaine de définition). Si c'est impossible, il indique dans une nouvelle fenêtre flottante les erreurs, l'utilisateur peut cliquer sur "Ok" ou sur la croix de cette fenêtre, ce qui a pour effet de la fermer. Si les modifications sont possibles, le programme considère deux cas.
    - Si les modifications ne sont pas susceptibles de changer les incertitudes, ModificationP se ferme, les modifications sont faites et la page principale est rafraichie.
    - Si les modifications sont susceptibles de changer les incertitudes, une nouvelle petite fenêtre flottante apparaît et explique que les incertitudes doivent être recalculées, et demande si l'utilisateur souhaite confirmer les modifications, ce à quoi l'utilisateur peut cliquer sur "Oui" ou sur "Non".
        - S'il clique sur "Oui", cette petite fenêtre se ferme ainsi que ModificationP. Les modifications sont alors faites, les incertitudes ne sont pas recalculées mais les sessions sous-jacentes passent dans un état "incertitudes non propagées" (voir plus loin) ; la page principale se rafraichit
        - S'il clique sur "Non", cette petite fenêtre se ferme, même action que s'il quitte cette petite fenêtre.
- Dans ModificationP, un bouton "Annuler" a le même effet que quitter la fenêtre par la croix

Les composantes RGB d'une couleur de référence ne sont modifiables que si elle n'a aucun profil utilisateur. Sinon, ces champs sont grisés dans ModificationP.

Dans DonnéesP, il y a aussi un bouton "Supprimer". Quand l'utilisateur clique dessus cela fait apparaître une petite fenêtre flottante demandant confirmation. Si des données plus loin dans la chaîne sont menacées, il indique aussi le nombre de chaque type d'élément qui vont être supprimés.

- S'il clique sur "Oui", cette petite fenêtre se ferme et DonnéesP se vide. L'élément est supprimé ainsi que toutes les données sous-jacentes et la page principale se rafraichit
- S'il clique sur "Non", cette petite fenêtre se ferme, même action que s'il quitte cette petite fenêtre.

Dans DonnéesP, il y a aussi un bouton "Dupliquer" qui copie l'élément et ses dépendances inférieures au même niveau dans l'arborescence, en reprenant les noms déjà donnés suivis de `(dupliqué)`

Dans DonnéesP, si c'est une session
- On indique le nombre d'essais dans la session : en particulier il y a 0 essai pour une session jamais lancée. On affiche bien les incertitudes des paramètres, mais on ne peut pas les modifier dans ModificationP.
- Il y a un bouton pour lancer la session, ou continuer la session s'il y avait déjà des essais dans la session.
- Il est indiqué si la session est dans l'état "incertitudes non propagées", quand une modification de ModificationP change les incertitudes, ou quand de nouvelles données de session sont apparues. Si les incertitudes affichées pour une session sont à jour, l'état de la session est "incertitudes propagées". Peu importe l'état de la session, un bouton permet de mettre à jour les incertitudes avec une barre de progression qui apparaît dans une nouvelle fenêtre : on ne peut rien modifier quand les incertitudes sont propagées ; prise en compte de l'échec, c'est-à-dire que les données avant recalcul sont dupliquées pour être restituées en cas d'échec et une fenêtre d'erreur explique les problèmes rencontrés.
- La version allégée des incertitudes propagées en ligne n'est jamais rapportée hors ligne ni stockée hors ligne, elle ne sert que pendant la session. Elle est entièrement recalculée si on continue une session déjà existante.
- Chaque session dépend des paramètres numériques (décrits dans [`parametres_notations.md`](parametres_notations.md)) dont elle est issue. Ces paramètres sont utilisés dans le code, ne sont pas modifiables directement dans l'interface mais ils peuvent être affichés si l'utilisateur le souhaite.

## Pendant une session

### Adaptation

Au lancement ou à la reprise d'une session, on affiche les consignes puis, à la confirmation de l'utilisateur ou l'appui sur Entrée, l'écran affiche la couleur de référence sur tout l'écran pendant $`t_{adapt}`$. Les calculs nécessaires au premier essai sont faits pendant ce temps ; s'ils ne sont pas terminés, l'adaptation est prolongée jusqu'à leur fin.

### Déroulement d'un essai $`n`$

- La plaquette $`n`$ apparaît à l'instant $`t^{on}_n`$. L'utilisateur peut répondre dès cet instant avec les quatre flèches du clavier : haut, bas, gauche, droite (ou 8, 2, 4, 6 ou z, s, q, d).
- La plaquette et le liseré s'effacent dès que l'utilisateur répond, ou au bout de $`t_{aff}`$ sans réponse.
- Si la plaquette s'est effacée sans réponse, le logiciel attend la réponse sans limite de temps. Un message discret demande de répondre, même au hasard.
- La réponse est donnée à l'instant $`t^{rep}_n`$. Elle est alors stockée. Le logiciel met ensuite à jour l'inférence en ligne, choisit la sonde suivante et génère la plaquette suivante, qui est prête à l'instant $`t^{prêt}_{n+1}`$.
- La plaquette suivante apparaît à l'instant $`t^{on}_{n+1} = \max(t^{rep}_n + t_{int} ; t^{prêt}_{n+1})`$.

Quand aucune plaquette n'est affichée, l'écran montre la couleur de référence sur tout l'écran.

### Fin de session

Le nombre d'essais n'est pas fixé à l'avance. Le nombre de réponses déjà données est affiché discrètement. L'utilisateur peut quitter la session à tout moment, y compris pendant l'adaptation ou un essai, et la continuer plus tard.

- Toutes les réponses déjà données sont conservées.
- Si l'utilisateur quitte alors qu'une plaquette a été affichée et n'a pas reçu de réponse, l'essai est enregistré comme abandonné. Il n'est pas compté dans le nombre d'essais, n'intervient pas dans la vraisemblance, et son numéro $`n`$ n'est jamais réutilisé.
- Les incertitudes ne sont pas automatiquement propagées : si au moins une nouvelle réponse a été donnée, l'état de la session devient "incertitudes non propagées".

## Représentation graphique des paramètres d'ellipses

Dans DonnéesP, si on consulte les données d'une session, un bouton "Graphique" permet de représenter graphiquement les objets suivants dans l'espace $`MB_{ind}`$, à l'échelle, avec possibilité de zoomer. Si l'état de la session est "incertitudes non propagées", on affiche quand même les dernières données d'incertitudes calculées. En particulier, si la session a 0 essai, ce seront les incertitudes a priori qui seront représentées.

D'abord on tire un échantillon d'une centaine de paramètres $`\eta`$ et $`\phi`$ selon leur distribution a posteriori.

- L'ellipse estimée est tracée en opaque. Les ellipses échantillonnées sont tracées en transparence.

- Le point copunctal deutan est tracé en opaque, ainsi que le point copunctal protan nominal. Les lignes de confusion reliant l'origine avec les points copunctaux deutan, tritan, et protan nominal sont tracées en opaque. Les points copunctaux protan échantillonnés sont tracés en transparence. Les lignes de confusion reliant l'origine avec le point copunctal protan échantillonné associé sont tracées en transparence.

- Le gamut isoluminant nominal de l'écran est tracé en opaque. Les gamuts isoluminants d'écrans échantillonnés sont tracés en transparence. Pour chaque gamut isoluminant, on ne trace que le polygone de la frontière.

- On place les points correspondant aux sondes de la session. Un symbole signifie que la réponse est correcte et un autre symbole signifie que la réponse est incorrecte.
