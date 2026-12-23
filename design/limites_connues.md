# Limites connues du projet SelfJND

Les limites sont classées par thèmes, puis par ordre d'importance.

## Limites liées au modèle colorimétrique

- L'espace LMS Smith-Pokorny n'est pas défini sur l'espace XYZ CIE 1931, mais sur sa version corrigée par Judd et Vos. Faute de savoir prendre en charge le spectre lumineux, le modèle applique une correction approchée et commet une erreur qu'il ne sait pas quantifier. L'erreur commise apparaît surtout dans les courtes longueurs d'onde.

- À couleur de référence fixée, on ne peut pas comparer les résultats des sessions faites par un même utilisateur sur des écrans différents, même s'ils sont parfaitement caractérisés. En effet, le logiciel ne supporte pas la caractérisation de l'écran en termes de spectre lumineux. En conséquence, il est naturel de considérer que la valeur $`a`$ mesurée dépend toujours de l'écran, ce qui justifie la chaîne de dépendance fixée dans [`livrable.md`](livrable.md).

- La couleur restituée par le code $`(0;0;0)_{RGB}`$ est supposée avoir la même chromaticité que celle restituée par $`(255;255;255)_{RGB}`$. Le modèle ne prend pas en charge les autres cas.

## Limites liées à l'inférence statistique

- Les particules restent corrélées après les pas de Metropolis-Hastings, donc le terme intra-$`\eta`$ décrit dans [`specification.md`](specification.md) est sous-estimé et le terme inter-$`\eta`$ obtenu par différence est surestimé. L'estimation de la variance Monte-Carlo totale n'est pas affectée.

- Bien que la propagation des incertitudes soit complète en dehors d'une session, la procédure Psi utilise une propagation allégée des incertitudes pendant la session. La sonde ne correspond donc pas exactement à celle qui minimise l'entropie. C'est un compromis entre vitesse de convergence et vitesse de calcul pendant la session.

- La distance à l'écran, la résolution et la luminance du blanc n'interviennent pas dans la vraisemblance donc leur incertitude n'est pas propagée. Leur présence pourrait devenir utile dans des versions ultérieures du projet.
