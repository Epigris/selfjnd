# Feuille de route du projet SelfJND

## Documents

- [`livrable.md`](livrable.md) : une page maximum ; décrit les objectifs du logiciel à distribuer ; quantités d'intérêt

- [`journal_des_decisions.md`](journal_des_decisions.md) : liste au fur et à mesure les choix auxquels on fait face seulement après la v0 ; contexte, options, décision, raison, raison du déclenchement d'une réouverture

- [`limites_connues.md`](limites_connues.md) : ce qu'on sait faux ou non mesuré

- [`parametres_notations.md`](parametres_notations.md) : liste les paramètres incertains, unités, a priori, niveau A/B/C, statut (provisoire, vérifié par simulation, etc.)

- [`interface.md`](interface.md) : décrit le comportement minimal de l'interface du logiciel

- `feuille_de_route.md` : trame à suivre pour la conception du logiciel

- [`specification.md`](specification.md) : description rigoureuse du modèle sans se justifier, équations, pseudo-code
    
## Niveau des paramètres

Un paramètre peut changer de niveau pendant la conception. Plus il y a de paramètres de niveau A, moins l'inférence sera rapide.

## Feuille de route globale

- Version v0 prototype du logiciel où tous les paramètres de niveau B ont des masses de dirac en la valeur nominale comme prior, et ces valeurs nominales sont grossières et non documentées
- Documenter les prior et validation partielle avec simulation
- Version v1 du logiciel et distribution

## Choses à faire tout de suite

- Documenter les priors
