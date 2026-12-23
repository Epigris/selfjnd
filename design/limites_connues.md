# Limites connues du projet SelfJND

Les limites sont classés par thèmes, puis par ordre d'importance.

## Limites liées au modèle colorimétrique

- L'espace LMS Smith-Pokorny n'est pas définie sur l'espace XYZ CIE 1931, mais sur sa version corrigée par Judd et Vos. Faute de savoir prendre en charge le spectre lumineux, le modèle commet une erreur qu'il ne sait pas quantifier. L'erreur commise apparaît surtout dans les courtes longueurs d'ondes. Il aurait été aussi possible d'utiliser une matrice de conversion cohérente avec CIE 1931, ce qui ne fait que déplacer le problème.

- À couleur de référence fixée, on ne peut pas comparer les résultats des sessions faites par un même utilisateur sur des écrans différents, même s'ils sont parfaitement caractérisés. En effet, le logiciel ne supporte pas la caractérisation de l'écran en terme de spectre lumineux. En conséquence, il est naturel de considérer que la valeur $`a`$ mesurée dépend toujours de l'écran, ce qui justifie la chaîne de dépendance fixée dans [`livrable.md`](livrable.md).

- La couleur restituée par le code $`(0;0;0)_{RGB}`$ est supposé avoir la même chromaticité que celle restituée par $`(255;255;255)_{RGB}`$. Le modèle ne prend pas en charge les autres cas.

## Limites liées à l'inférence statistiques

- Les particules restent corrélées après les pas de Metropolis-Hastings, donc l'erreur intra-$`\eta`$ annoncée dans [`specification.md`](specification.md) est sous-estimée.

- Bien que la propagation des incertitudes est complète en dehors d'une session, la procédure Psi utilise une propagation allégée des incertitudes pendant la session. La sonde ne correspond donc pas exactement à celle qui minimise l'entropie. C'est un compromis entre vitesse de convergence et vitesse de calcul pendant la session.

- La distance à l'écran, la résolution et la luminance du blanc n'interviennent pas dans la vraisemblance donc leur incertitude n'est pas propagée. Leur présence pourrait devenir utile dans des versions ultérieures du projet.
