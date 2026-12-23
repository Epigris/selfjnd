# Feuille de route du projet SelfJND

## Documents

- [`livrable.md`](livrable.md) : une page maximum ; décrit les objectifs du logiciel à distribuer ; quantités d'intérêts

- `journal_des_decisions.md` : liste au fur et à mesure les choix auquel on fait face seulement après la v0 ; contexte, options, décision, raison, raison du déclenchement d'une réouverture

- [`limites_connues.md`](limites_connues.md) : ce qu'on sait faux ou non mesuré

- [`parametres_notations.md`](parametres_notations.md) : liste les paramètres incertains, unités, a priori, niveau A/B/C, statut (provisoire, vérifié par simulation, etc)

- [`interface.md`](interface.md) : décrit le comportement minimal de l'interface du logiciel

- `feuille_de_route.md` : trame à suivre pour la conception du logiciel

- [`specification.md`](specification.md) : description rigoureuse du modèle sans se justifier, équations, pseudo-code
    
## Niveau des paramètres

Un paramètre peut changer de niveau pendant la conception. Plus il y a de paramètres de niveau A, moins l'inférence sera rapide.

## Feuille de route globale

- Version v0 prototype du logiciel avec que des paramètres de niveau C sans documentation rigoureuse, ou niveau A et B pour certaines quantités d'intérêts mais a priori grossier
- Identifier les paramètres qui vont finalement appartenir aux niveaux A,B et C après validation partielle et simulations
- Version v1 du logiciel et distribution

## Choses à faire tout de suite

- Remplir la section Gestion des graines aléatoires de la [spec](specification.md#gestion-des-graines-aléatoires)
- matrice XYZ -> LMS
- valeurs nominales et a priori
- Constantes k de normalisation des axes
- Loi de l'amplitude, et lien entre mu et A
- Produire le prototype v0
