# Livrable du projet SelfJND

## Objectifs
Distribuer en open-source un logiciel, nommé SelfJND, qui mesure les capacités de discrimination des couleurs sur un écran d'ordinateur personnel avec des incertitudes propagées depuis des distributions a priori [Attention, pour le prototype version v0, seuls les 3 paramètres d'ellipse ont des incertitudes mises à jour c'est-à-dire de niveau A, et les autres paramètres sont fixes, c'est-à-dire de niveau C]

## Logiciel final
Le logiciel est codé en Python et est le plus léger possible. La couleur de background utilisée dans les fenêtres est un gris moyen et les couleurs utilisées pour les différents éléments doivent être pensées pour être facilement distinguables pour les dichromates. L'utilisateur peut changer le color scheme à tout moment. Dans le logiciel, l'utilisateur peut choisir la couleur de référence autour de laquelle il veut trouver l'ellipse de discrimination. Les paramètres de l'écran et de l'utilisateur sont pris en compte par le modèle pendant une session, c'est-à-dire le moment où des plaquettes sont présentées à l'utilisateur pour mesurer les ellipses.

### Chaîne de dépendance
Dans la chaîne de dépendance ci-dessous, un élément dépend de ceux qui le précèdent dans la chaîne. Un élément ne dépend pas de ceux qui le suivent dans la chaîne. Rigoureusement, on ne peut comparer des données que si celles qui les précèdent sont les mêmes.

Profil écran -> Couleur de référence -> Profil utilisateur -> Session

### Espace colorimétrique
L'espace absolu utilisé est l'espace LMS Smith-Pokorny. On l'exploite pour définir un espace MacLeod-Boynton individualisé dans lequel les calculs sont effectués et les résultats rapportés à l'utilisateur.

### Mesures et calibration

Dans ce projet, on ne demande pas à l'utilisateur d'appliquer un profil ICC : le logiciel calibre lui-même ses sorties afin d'afficher les stimuli cibles.

Tous les paramètres utiles à cette calibration peuvent être rentrés manuellement.

Six paramètres peuvent être mesurés par autocalibration, c'est-à-dire sans matériel
- trois gammas : égaliser un aplat avec une alternance horizontale noir/primaire (signaler l'importance de px physique = px logique)
- résolution de l'écran : carte bancaire
- distance à l'écran : tache aveugle
- paramètre $`a`$ du plan d'isoluminance individuel : mouvement minimal ; adaptation préalable à la couleur de référence obligatoire

Des guides sur les ordres de grandeur sont donnés et les valeurs par défaut sont toujours proposées. On suggère d'utiliser l'EDID.

### Session
Graine aléatoire stockée  
Possibilité de quitter la session à tout moment  
Adaptation à la couleur de référence obligatoire en début de session  
Affichage plaquette, 4 choix forcés : trouver la position d'un motif en forme de secteur d'anneau d'un quart de tour  
Procédure adaptative Psi pour le choix des sondes

## Distribution
La conception du projet est en français. On distribue en anglais :

- le code source du logiciel final v1
- une documentation en deux parties : utilisation du logiciel + explication du modèle
