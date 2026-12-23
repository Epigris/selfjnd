# Spécification scientifique du projet SelfJND

Il y a beaucoup plus d'objets mathématiques dans ce document que de symboles disponibles dans les alphabets latin et grec. Il y a donc des conflits de notations, mais les indices et le contexte savent lever les éventuelles ambiguïtés.

## Espaces colorimétriques

### Restitution des couleurs à l'écran

On spécifie ici la conversion entre les espaces $`RGB`$ et $`XYZ`$ CIE 1931.

On suppose que la restitution des couleurs est additive entre les canaux et que la chromaticité est constante pour toutes les valeurs d'une primaire sur son canal.

D'abord on considère la fonction $`u(x,y) = (x/y;1;\frac {1-x-y}y)_{XYZ}`$ définie sur le diagramme de chromaticité $`xy`$. Ensuite, on pose $`U`$ la matrice dont les colonnes correspondent aux trois primaires, et dont les lignes sont les composantes de la fonction $`u`$ évaluées en ces primaires. Ensuite, on pose $`W = L_{blanc}u(x_W,y_W)`$. On résout $`UY^{max}=W`$ d'inconnue $`Y^{max} = (Y_R^{max};Y_G^{max};Y_B^{max})`$ puis on pose $`P=U \mathrm{diag}(Y^{max})`$ dont on note $`P_c`$ les colonnes pour tout canal $`c`$ parmi le rouge, le vert ou le bleu.

Soit $`c`$ un canal fixé. Pour toute valeur $`V_c \in [0,255]`$, on pose $`v_c = V_c/255`$. Les coordonnées dans l'espace $`XYZ`$ du canal sont données par $`P_c \left( \frac 1{C_{blanc/noir}} + \left( 1-\frac 1{C_{blanc/noir}} \right)v_c^{\gamma_c}\right)`$.

Enfin, la couleur restituée par le code $`(V_R,V_G,V_B)_{RGB}`$ est la somme des trois stimulus calculés précédemment dans l'espace $`XYZ`$.

Pour passer de $`XYZ`$ à $`RGB`$, il faut faire les opérations inverses. Pour que la valeur $`RGB`$ obtenue soit exploitable pour l'écran, il suffit d'ajouter une quantification 8 bits. On introduit ainsi un opérateur de quantification $`Q`$ qui arrondit chaque composante à l'entier le plus proche via $`\lfloor composante + 1/2 \rfloor`$.

### Conversion XYZ à LMS

On passe de l'espace $`XYZ`$ CIE 1931 à l'espace $`LMS`$ Smith-Pokorny par la transformation linéaire $`LMS = M_{SP} M_{JV} XYZ`$.

- $`M_{JV}`$ est la correction approchée de Judd-Vos, qui convertit $`XYZ`$ CIE 1931 en $`XYZ`$ Judd-Vos à un facteur global près :
$`M_{JV} = \begin{pmatrix} 1.02701 & -0.00017 & -0.00009 \\ 0.01140 & 1.01484 & 0.00764 \\ 0.00004 & 0.00029 & 0.99245 \end{pmatrix}`$.
- $`M_{SP}`$ convertit $`XYZ`$ Judd-Vos en $`LMS`$ Smith-Pokorny :
$`M_{SP} = \begin{pmatrix} 0.15514 & 0.54312 & -0.03286 \\ -0.15514 & 0.45684 & 0.03286 \\ 0 & 0 & 0.01608 \end{pmatrix}`$.

### Individualisation de l'espace LMS

- Dans une session, on fixe une couleur de référence $`(L^{ref};M^{ref};S^{ref})`$ dans l'espace $`LMS`$.
- Avant tout, on considère plutôt l'espace en contraste de cône, c'est-à-dire qu'on reparamétrise l'espace ainsi :
    - $`c_L = (L-L^{ref}) / L^{ref}`$
    - $`c_M = (M-M^{ref}) / M^{ref}`$
    - $`c_S = (S-S^{ref}) / S^{ref}`$.

On note $`LMS_c`$ l'espace obtenu : son origine est la couleur de référence et chaque axe est normalisé par la composante correspondante de la couleur de référence dans $`LMS`$.
- On paramétrise le plan d'isoluminance individuel par $`w`$ strictement positif défini de sorte que $`wc_L + c_M = 0`$ soit le plan d'isoluminance individuel. On utilise de façon équivalente $`aL + M = cste = aL^{ref} + M^{ref}`$ avec $`w = aL^{ref}/M^{ref}`$.
- Ensuite, l'espace $`DKL`$ individuel est décrit par ces trois coordonnées :
    - $`x_{L-M} = k_{L-M} (c_L - c_M)/(1+w)`$
    - $`x_S = k_S \left( c_S - (wc_L + c_M)/(1+w) \right)`$
    - $`x_{lum} = k_{lum} (wc_L + c_M)/(1+w)`$

Avec $`k_{L-M}`$, $`k_S`$ et $`k_{lum}`$ des constantes de normalisation strictement positives.
$`DKL_{ind}`$ est l'espace de travail : on va choisir les sondes et considérer les ellipses dans le plan engendré par les axes $`L-M`$ et $`S`$, c'est-à-dire défini par $`x_{lum}=0`$ et qu'on appelle plan d'isoluminance individuel.

- Un point du plan d'isoluminance individuel de coordonnées $`(x_{L-M};x_S;0)`$ dans $`DKL_{ind}`$ a pour contrastes $`(x_{L-M}/k_{L-M}; -wx_{L-M}/k_{L-M}; x_S/k_S)`$ dans $`LMS_c`$. Bien que le plan d'isoluminance individuel dépende de $`w`$, la relation $`(x_{L-M};x_S) = (k_{L-M}c_L; k_Sc_S)`$ n'en dépend pas. Projeter le long de l'axe $`c_M`$ sur le plan $`c_M=0`$ (c'est-à-dire retirer la deuxième coordonnée dans $`LMS_c`$) réalise une bijection entre le plan d'isoluminance individuel et les contrastes $`(c_L; c_S)`$ sans dépendre de $`w`$. Dans le plan d'isoluminance individuel, les coordonnées sur les axes $`L-M`$ et $`S`$ sont, à l'échelle près, les contrastes des cônes $`L`$ et $`S`$.

- On dit que deux couleurs ont la même chromaticité si elles appartiennent à la même demi-droite ouverte issue du noir absolu $`L=M=S=0`$ dont les coordonnées sont $`(0;0;-k_{lum})`$ dans $`{DKL_{ind}}`$. On construit le diagramme de chromaticité, noté $`MB_{ind}`$, par la relation $`(x'_{L-M};x'_S) = (x_{L-M};x_S)/(1+x_{lum}/k_{lum})`$ définie pour $`x_{lum} > -k_{lum}`$ : ce sont les coordonnées $`(k_{L-M}c_L;k_S c_S)`$ de la couleur de même chromaticité sur le plan d'isoluminance individuel. L'intérêt de cette construction est que les objets inclus dans des plans d'isoluminance individuels issus de $`w`$ différents sont décrits dans $`MB_{ind}`$ par la même formule $`(k_{L-M}c_L;k_S c_S)`$ : ce diagramme de chromaticité sert à représenter graphiquement tous les objets sur une carte 2D commune par projection centrale.

### Conversion globale

- On note $`\Gamma`$ la fonction de correction gamma $`\Gamma(V) = ((V_c/255)^{\gamma_c})_c`$ et $`G`$ la transformation affine qui termine la conversion vers l'espace $`DKL_{ind}`$.
- On note $`T = G \circ \Gamma`$ qui convertit une valeur $`RGB`$ en une valeur dans $`DKL_{ind}`$.
- On définit $`T^{-1}`$ la fonction inverse quand les calculs sont possibles.
- La projection centrale d'une couleur de $`DKL_{ind}`$ sur $`MB_{ind}`$ est notée $`\Pi`$ : $`\Pi(x_{L-M};x_S;x_{lum}) = \frac {(x_{L-M};x_S)}{1+x_{lum}/k_{lum}}`$.
- On note $`\iota`$ le plongement de $`MB_{ind}`$ dans le plan d'isoluminance individuel de $`DKL_{ind}`$ $`\iota(x'_{L-M};x'_S) = (x'_{L-M};x'_S;0)`$.

### Visualisation

#### Géométrie

$`DKL_{ind}`$ est un espace affine dont l'origine $`(0;0;0)_{DKL_{ind}}`$ est la couleur de référence. Un vecteur correspond à une variation de couleur mais cet espace colorimétrique n'est pas fait pour être perceptuellement uniforme. Les plans $`x_{lum} = cste`$ sont des plans d'égale luminance individuelle. Une demi-droite d'origine le noir absolu $`(0;0;-k_{lum})_{DKL_{ind}}`$ est composée des couleurs d'une même chromaticité mais de luminances différentes.
Ainsi le diagramme de chromaticité $`MB_{ind}`$ s'obtient comme une carte affine du plan projectif : on projette les couleurs sur le plan $`x_{lum} = 0`$ depuis le noir absolu et le noir absolu n'a pas de chromaticité.

#### Domaine positif et points copunctaux

Le domaine positif $`L,M,S \ge 0`$ est un trièdre convexe admettant le noir absolu comme sommet. Il en est de même pour son image dans $`DKL_{ind}`$ où les trois arêtes sont les demi-droites d'origine le noir absolu $`(0;0;-k_{lum})_{DKL_{ind}}`$ et passant par les points $`(-k_{L-M};-k_S;0)_{DKL_{ind}}`$, $`(k_{L-M}/w;-k_S;0)_{DKL_{ind}}`$ et $`(0;k_S;-k_{lum})_{DKL_{ind}}`$. Les chromaticités du domaine positif sont celles qui sont dans la demi-bande définie par $`-k_{L-M} \le x'_{L-M} \le k_{L-M}/w`$ et $`x'_S \ge -k_S`$.

Les points copunctaux correspondent aux chromaticités qui n'excitent théoriquement qu'un seul type de cône parmi $`L`$, $`M`$ et $`S`$ :
- protan : $`(k_{L-M}/w;-k_S)_{MB_{ind}}`$ n'excite que le cône $`L`$
- deutan : $`(-k_{L-M};-k_S)_{MB_{ind}}`$ n'excite que le cône $`M`$
- tritan : l'infini vers $`+x'_S`$ n'excite que le cône $`S`$

On remarque que seul le point copunctal protan dépend de $`w`$. Sa représentation graphique dans $`MB_{ind}`$ est donc incertaine.

### Bord du gamut le long d'une direction

- La composition $`G^{-1}\circ \iota`$ est affine. Pour une direction $`e_\theta = (\cos \theta;\sin \theta)`$ de $`MB_{ind}`$, on écrit $`G^{-1}\circ \iota(r e_\theta) = g_0 + r g_\theta`$ pour $`r \ge 0`$.
- $`g_0`$ est l'image de la couleur de référence. On vérifie en début de session que $`g_0 \in [\mu;1-\mu]^3`$. Sinon, la session est refusée.
- On pose $`r^{max}_\theta`$ le plus grand $`r`$ tel que $`g_0 + r g_\theta \in [\mu;1-\mu]^3`$. On le calcule composante par composante :
    - si $`g_{\theta,c} > 0`$, la borne est $`(1-\mu-g_{0,c})/g_{\theta,c}`$
    - si $`g_{\theta,c} < 0`$, la borne est $`(\mu-g_{0,c})/g_{\theta,c}`$
    - si $`g_{\theta,c} = 0`$, il n'y a pas de borne
    - $`r^{max}_\theta`$ est le minimum de ces bornes

## Définition géométrique des plaquettes

Plaquettes : disque de diamètre 4° de champ de vision au centre de l'écran (hypothèse petits angles : $`pixels = resolution \times distance \times \theta`$)

Pseudo-code de la construction d'un disque :
- masque du disque = $`x^2+y^2 \le 1`$
- masque du motif = intersection de $`x^2+y^2 \in [0.4^2;0.8^2]`$ et un des quadrants délimités par $`x^2=y^2`$ tiré uniformément
- tirage des centres des pastilles uniformément : taille glouton bornée par une taille maximale et limitée par un écart avec les autres pastilles et le bord du disque ; On impose une limite dans le nombre de pastilles tirées à $`N_{tirages}`$ 
- couleur des pastilles avec bruit de luminance : [quelle loi pour le bruit ? Peut-être multiplier chaque composante dans RGB linéaire, ou espace linéairement équivalent, par 1+\varepsilon avec \varepsilon uniforme entre -A et A]
    - si son centre est dans le masque motif : couleur sonde
    - sinon, couleur de référence
- couleur de référence sans bruit en dehors des pastilles et du disque
- liseré extérieur tout autour du disque ; 0.05° d'angle, un grand pourcentage de la luminance de la couleur de référence

On déduit d'une session la géométrie de l'ellipse de discrimination centrée en la couleur de référence : trois paramètres libres

## Modèle psychophysique

### Description de l'ellipse de discrimination

L'ellipse de discrimination est décrite par l'ensemble des $`x'=(x'_{L-M};x'_S)`$ dans $`MB_{ind}`$ vérifiant $`x'^\top \Sigma^{-1}x'=1`$ avec $`\Sigma`$ une matrice 2×2 symétrique définie positive. On paramétrise cette matrice par son logarithme matriciel, c'est-à-dire $`\Sigma = e^{2s} \left( \cosh \varepsilon I_2 + \frac{\sinh \varepsilon}{\varepsilon} \begin{pmatrix} u & v \\ v & -u \end{pmatrix} \right)`$ avec $`\varepsilon = \sqrt{u^2+v^2}`$. On prolonge $`\frac{\sinh \varepsilon}{\varepsilon}`$ en 0 par 1. On remarque que $`\Sigma^{-1}=e^{-2s} \left( \cosh \varepsilon I_2 - \frac{\sinh \varepsilon}{\varepsilon} \begin{pmatrix} u & v \\ v & -u \end{pmatrix} \right)`$.

Cette ellipse appartient au diagramme $`MB_{ind}`$ sans devoir dépendre de $`w`$. Les trois paramètres $`(s,u,v)`$ sont les paramètres de l'ellipse utilisés pendant l'inférence. Leur support est $`\mathbb R^3`$ entier.

Les grandeurs utiles à rapporter à l'utilisateur sont les suivantes :
- Demi-petit axe : $`e^{s-\varepsilon/2}`$
- Demi-grand axe : $`e^{s+\varepsilon/2}`$
- Inclinaison du grand axe : $`\frac 12 \mathrm{atan2}(v,u)`$ dans $`]-\pi/2,\pi/2]`$, et vaut 0 si $`u=v=0`$

### Fonction psychométrique

- La distance normalisée est $`d(x') = \sqrt{x'^\top \Sigma^{-1}x'}`$
- La probabilité d'obtenir une réponse correcte quand la sonde est à distance $`d`$ est modélisée par la fonction psychométrique $`\psi(d) = \frac 14 + (1-\frac 14 - \lambda)F(d)`$ où $`F(d) = 1-2^{-d^\beta}`$. Le paramètre $`\beta`$ de la forme de la fonction psychométrique ne dépend pas de la direction de la sonde. Le taux de lapse $`\lambda`$ est strictement compris entre 0 et 3/4 et ne dépend pas non plus de la direction de la sonde.

## Inférence bayésienne

On introduit d'abord les deux types de paramètres
- On note $`\phi`$ tous les paramètres de niveau A. Ici, ce sont les trois paramètres géométriques de l'ellipse.
- On note $`\eta`$ tous les paramètres de niveau B ou C.

On suppose que les vrais paramètres existent et on les note $`\eta_0`$ et $`\phi_0`$. On introduit ensuite la notation $`\hat \eta`$ et $`\hat \phi`$ qui unifie la notion de valeur nominale et de valeur estimée pour $`\eta_0`$ et $`\phi_0`$ respectivement. Les valeurs nominales sont celles qui sont renseignées par l'utilisateur dans l'interface. Voir [`parametres_notations.md`](parametres_notations.md) pour la définition des distributions a priori et des estimateurs de chaque paramètre.

On introduit enfin les données qui vont intervenir dans la vraisemblance
- On note $`\mathcal D = \{(x'^{dem}_n, V_n,r_n)\}_{n=1}^N`$ toutes les données d'une session de $`N`$ essais où pour tout essai $`n`$ :
    - $`x'^{dem}_n`$ est la sonde exprimée dans l'espace $`MB_{ind}`$ nominal
    - $`V_n`$ contient la valeur RGB de la sonde sans bruit effectivement envoyée à l'écran : le bruit de luminance ne va pas rentrer en compte dans la vraisemblance
    - $`r_n`$ vaut 1 si la réponse est correcte et 0 sinon

La sonde sans bruit vraiment restituée a pour coordonnées $`T_{\eta_0}(V_n)`$ dans l'espace $`DKL_{ind}`$ vrai de l'utilisateur. On a aussi $`V_n = Q\circ T_{\hat \eta}^{-1}\circ \iota(x'^{dem}_n)`$.

### Modèle d'inférence

Avant la session, $`\eta`$ et $`\phi`$ ont des a priori $`p(\eta)`$ et $`p(\phi)`$ indépendants. On suppose que la réponse ne dépend que de la chromaticité de la sonde. On pose $`x'_n(\eta) = \Pi \circ T_{\eta}(V_n)`$.

Le modèle génératif est $`r_n \mid \phi, \eta \sim \mathcal B(\psi_\eta(d_n))`$ pour tout essai $`n`$, avec $`d_n = \sqrt{x'^\top_n(\eta) \Sigma(\phi)^{-1}x'_n(\eta)}`$. Les essais sont supposés indépendants conditionnellement aux paramètres $`\phi`$ et $`\eta`$, d'où la vraisemblance $`\mathcal L(\mathcal D \mid \phi, \eta) = \prod_n \psi_\eta(d_n)^{r_n}(1-\psi_\eta(d_n))^{1-r_n}`$. On définit la log-vraisemblance d'un essai $`n`$ par $`l(\phi;\eta,x'_n,r_n)=r_n\log \psi_\eta(d_n)+(1-r_n)\log(1-\psi_\eta(d_n))`$.

La formule d'actualisation des distributions fait intervenir une distribution coupée
$`p_{cut}(\phi,\eta \mid \mathcal D) = p(\eta)p(\phi \mid \mathcal D, \eta)`$
avec $`p(\phi \mid \mathcal D, \eta) = \frac 1Z p(\phi)\mathcal L(\mathcal D \mid \phi, \eta)`$ où $`Z = \int p(\phi') \mathcal L(\mathcal D \mid \phi', \eta) d\phi'`$ est la fonction de partition.

### Algorithme de propagation

L'algorithme utilisé appartient à la famille des algorithmes Monte-Carlo séquentiels. Pour approximer la distribution coupée, il s'agit de fixer des tirages de $`N_\eta`$ paramètres $`\eta_i`$ puis de mettre à jour les poids de $`N_\phi`$ particules pour le paramètre $`\phi`$ pour chaque $`i`$, avec un système de rajeunissement des particules quand les poids sont trop dégénérés comprenant un rééchantillonnage et des pas de Metropolis-Hastings.

L'algorithme sera employé dans deux modes d'utilisation.
- Le mode en ligne, c'est-à-dire pendant une session, fait tourner l'algorithme avec $`N_\eta = 1`$ sur la valeur nominale $`{\eta_1 = \hat \eta}`$. Cette version allégée est celle utilisée pour la procédure Psi.
- Le mode hors ligne, c'est-à-dire en dehors d'une session, rejoue les $`N`$ essais de la session enregistrés pour chacun des $`N_\eta`$ tirages. Cette version complète est celle utilisée pour inférer toutes les incertitudes.

#### État de l'algorithme

Pour chaque $`i \in \{1,\dots,N_\eta\}`$, l'état contient :
- $`\eta_i`$ fixé pendant tout l'algorithme
- les particules $`\phi_{i,j}`$ pour $`j \in \{1,\dots,N_\phi\}`$
- les log-poids $`\log w_{i,j}`$ normalisés de sorte que $`\sum_j w_{i,j}=1`$.
- les log-vraisemblances cumulées $`\Lambda_{i,j} = \sum_{m \le n} l(\phi_{i,j};\eta_i,x'_{m,i},r_m)`$

#### Initialisation

Pour chaque $`i \in \{1,\dots,N_\eta\}`$ :
- On tire $`\eta_i \sim p(\eta)`$, sauf dans la version en ligne où on fixe $`N_\eta = 1`$ et $`{\eta_1 = \hat \eta}`$. [décrire les raisons de rejeter un tirage $`i`$, par exemple primaires alignées ou sortie du locus. Peut-être trouver des critères de refus de la session, par exemple s'il y a trop de rejets ?]
- On tire $`\phi_{i,j}`$ selon $`p(\phi)`$
- On pose $`\log w_{i,j} = -\log N_\phi`$ et $`\Lambda_{i,j}=0`$

#### Mise à jour après l'essai $`n`$

Pour chaque $`i \in \{1,\dots,N_\eta\}`$ :
- On calcule $`x'_{n,i} = \Pi \circ T_{\eta_i}(V_n)`$. On vérifie que $`x_{lum} > -k_{lum}`$ et sinon on passe au $`i`$ suivant [dire quoi faire concrètement des i problématiques en ligne et hors ligne]
- Repondération :
    - On calcule $`l_{i,j} = l(\phi_{i,j};\eta_i,x'_{n,i},r_n)`$
    - On modifie $`\Lambda_{i,j} += l_{i,j}`$ et $`\log w_{i,j} += l_{i,j}`$
    - On normalise les poids avec un log-sum-exp
- Diagnostic : on pose $`ESS_i = 1/\sum_j w_{i,j}^2`$
- Si $`ESS_i < \tau_{ESS} N_\phi`$, on effectue un rajeunissement des particules :
    - On pose $`\hat {Cov}_i`$ la covariance pondérée des $`\phi_{i,j}`$ par les poids $`w_{i,j}`$. On régularise en posant $`C_i = c_{prop}\hat {Cov}_i + \delta I_3`$. On note $`L_i`$ la factorisation de Cholesky de $`C_i`$.
    - Rééchantillonnage systématique
        - On tire $`U \sim \mathcal U([0,1[)`$.
        - Pour tout $`j`$, on pose $`a_j`$ le plus petit indice $`k`$ tel que $`\sum_{k' \le k} w_{i,k'} > (j-1+U)/N_{\phi}`$ (parcourir les sommes cumulées des poids et les seuils en même temps)
        - On remplace $`(\phi_{i,j},\Lambda_{i,j})`$ par $`(\phi_{i,a_j},\Lambda_{i,a_j})`$
    - Pas de Metropolis-Hastings : on répète $`N_{MCMC}`$ fois, pour tout $`j`$ :
        - On propose $`\phi^* = \phi_{i,j} + L_iz`$ avec $`z \sim \mathcal N(0,I_3)`$
        - On note $`\Lambda^* = \sum_{m\le n} l(\phi^*;\eta_i,x'_{m,i}, r_m)`$
        - On considère la log-probabilité d'acceptation $`\log \alpha = \log p(\phi^*) + \Lambda^* - \log p(\phi_{i,j})- \Lambda_{i,j}`$
        - On tire $`U' \sim \mathcal U([0,1[)`$
        - Si $`\log U' < \log \alpha`$, on accepte la proposition, c'est-à-dire qu'on remplace $`(\phi_{i,j},\Lambda_{i,j})`$ par $`(\phi^*,\Lambda^*)`$
    - On remet les poids à $`\log w_{i,j} = -\log N_\phi`$
- Journal de diagnostic : on enregistre $`ESS_i`$, le fait qu'un rééchantillonnage a eu lieu ou non, et le taux d'acceptation du pas de Metropolis-Hastings.

À la fin de cette mise à jour, le poids d'un couple $`(\eta_i,\phi_{i,j})`$ est finalement $`W_{i,j}=w_{i,j}/N_\eta`$.

### Exploiter les échantillons

Pour toute fonction réelle ou vectorielle $`f`$ mesurable de $`(\eta,\phi)`$, la question est de savoir estimer $`\mathbb E_{cut}[f] = \mathbb E[\mathbb E[f(\eta,\phi) \mid \mathcal D, \eta]] = \int \int f(\eta,\phi)p(\eta)p(\phi \mid \mathcal D,\eta)d\phi d\eta = \int p(\eta) m(\eta) d\eta`$ avec $`m(\eta) = \mathbb E[f(\eta,\phi) \mid \mathcal D, \eta]`$

Il suffit de considérer $`{\hat{\mathbb E}[f] = \sum_{i=1}^{N_\eta} \sum_{j=1}^{N_\phi} W_{i,j} f(\eta_i,\phi_{i,j})=\frac 1{N_\eta} \sum_{i=1}^{N_\eta} \hat m_i}`$ où $`{\hat m_i = \sum_{j=1}^{N_\phi} w_{i,j} f(\eta_i,\phi_{i,j})}`$ estime $`m(\eta_i)`$.

En particulier, pour estimer le quantile pondéré au niveau $`q`$ de $`f(\eta,\phi)`$ à valeurs réelles, on trie les valeurs $`f(\eta_i,\phi_{i,j})`$ dans l'ordre croissant et on cumule les poids $`W`$ correspondants. Puis, on retient la première valeur dont le poids cumulé dépasse ou égale $`q`$.

On admet que $`{\hat{\mathbb E}[f]}`$ converge vers $`\mathbb E_{cut}[f]`$ quand $`N_\eta`$ et $`N_\phi`$ tendent vers l'infini. [le justifier, au moins renvoyer à la référence]

L'estimateur $`\hat m_i`$ de $`m(\eta_i)`$ est de biais $`O(1/N_\phi)`$ [le justifier, au moins renvoyer à la référence]

La variance Monte-Carlo de $`{\hat{\mathbb E}[f]}`$ est approximativement la somme de deux termes :
- $`\mathrm{Var}_{p(\eta)}[m(\eta)]/N_\eta`$ qui mesure la variance inter-$`\eta`$ 
- $`\frac 1{N^2_\eta} \sum_i \frac {\mathrm{Var}[f \mid \mathcal D, \eta_i]}{ESS_i}`$ qui mesure la variance intra-$`\eta`$

Pour $`N_\eta \ge 2`$, on estime directement cette somme par $`S^2/N_\eta`$, où $`S^2`$ est la variance empirique non biaisée des $`\hat m_i`$. On estime le terme intra-$`\eta`$ par la formule ci-dessus, avec la variance pondérée des particules, et le terme inter-$`\eta`$ par différence, ramenée à 0 si elle est négative. [le justifier, au moins renvoyer à la référence]

## Procédure Psi

La procédure Psi choisit la sonde demandée $`x'^{dem}_n`$ à chaque essai $`n`$ dans l'espace $`MB_{ind}`$ nominal. Une fraction $`p_{alea}`$ des sondes est tirée au hasard parmi les candidates au lieu d'être choisie par Psi.
Le code RGB envoyé à l'écran est $`V_n = Q\circ T_{\hat \eta}^{-1}\circ \iota(x'^{dem}_n) = Q\circ \Gamma_{\hat \eta}^{-1} \circ G_{\hat \eta}^{-1}\circ \iota(x'^{dem}_n)`$.
La mise à jour en ligne n'utilise pas $`x'^{dem}_n`$ mais $`{x'_n(\hat \eta) = \Pi \circ T_{\hat \eta}(V_n)}`$ pour estimer la couleur vraiment affichée à l'écran.

La procédure Psi utilise uniquement la propagation des incertitudes dans sa version allégée, où $`N_\eta = 1`$ et $`{\eta_1 = \hat \eta}`$. On note donc simplement $`\phi_j`$ et $`w_j`$ les particules et les poids de cet état.

### Construction des candidates à l'essai $`n`$

- On fixe $`N_{dir}`$ directions $`\theta_k = 2\pi k/N_{dir}`$ pour $`k \in \{0,\dots,N_{dir}-1\}`$.
- On fixe $`N_{rad}`$ facteurs $`\kappa_l`$ en progression géométrique entre $`\kappa_{min}`$ et $`\kappa_{max}`$.
- On calcule la moyenne pondérée $`\bar \phi = \sum_j w_j \phi_j`$ et on pose $`\hat \Sigma = \Sigma(\bar \phi)`$.
- Pour chaque direction, on calcule le rayon de l'ellipse estimée $`\hat \rho_k = 1/\sqrt{e_{\theta_k}^\top \hat \Sigma^{-1} e_{\theta_k} }`$.
- Pour chaque couple $`(k,l)`$ :
    - On pose $`{r_{k,l} = \kappa_l \hat \rho_k}`$ tronqué par la limite du gamut $`r^{max}_{\theta_k}`$, et on pose $`x'^{dem}_{k,l} = r_{k,l} e_{\theta_k}`$
    - On calcule $`V_{k,l} = Q\circ T_{\hat \eta}^{-1}\circ \iota(x'^{dem}_{k,l})`$
    - On calcule la sonde affichée $`{x'_{k,l} = \Pi \circ T_{\hat \eta}(V_{k,l})}`$
- On retire les candidates dont $`V_{k,l}`$ est égal à $`(V_R^{ref}, V_G^{ref}, V_B^{ref})`$
- On fusionne les candidates de même $`V_{k,l}`$ en gardant le plus petit $`\kappa`$ (et si égalité on prend le plus petit $`k`$). On note $`\mathcal C_n`$ l'ensemble obtenu. [dire quoi faire si C_n est vide]

### Valeur informative d'une candidate

- Si $`N_{Psi} < N_\phi`$, on tire $`N_{Psi}`$ particules par rééchantillonnage systématique (comme décrit plus haut) et on leur donne des poids $`1/N_{Psi}`$. Elles servent seulement à ce calcul : l'état de l'algorithme de propagation n'est pas modifié.
- On note $`h(p) = -p\log_2 p - (1-p)\log_2(1-p)`$ l'entropie binaire.
- On précalcule $`\Sigma(\phi_j)^{-1}`$ pour toutes les particules, une fois par essai.
- Pour toute candidate $`c \in \mathcal C_n`$ et toute particule $`j`$, on calcule $`{p_{j,c} = \psi_{\hat \eta}(d_{j,c})}`$ avec $`d_{j,c} = \sqrt{x'^\top_c \Sigma(\phi_j)^{-1} x'_c}`$.
- On calcule la probabilité prédictive de réponse correcte $`\bar p_c = \sum_j w_j p_{j,c}`$.
- On calcule l'information mutuelle entre la réponse et $`\phi`$ : $`I_c = h(\bar p_c) - \sum_j w_j h(p_{j,c})`$.

### Choix de la sonde

- On tire $`U \sim \mathcal U([0,1[)`$.
- Si $`n \le N_{init}`$ ou $`U < p_{alea}`$, on choisit $`c`$ uniformément dans $`\mathcal C_n`$.
- Sinon, on choisit $`c`$ qui maximise $`I_c`$. En cas d'égalité, on départage uniformément.
- On pose $`x'^{dem}_n = x'^{dem}_c`$. On envoie $`V_n = V_c`$ à l'écran et on transmet $`{x'_n(\hat \eta) = x'_c}`$ à la mise à jour en ligne.

### Journal de la procédure Psi

- Pour l'essai $`n`$, on enregistre : $`\theta`$ et $`\kappa`$ de la sonde, si le rayon a été tronqué par le gamut, si le choix est aléatoire, $`I_c`$ et $`\bar p_c`$ de la sonde choisie, $`\max_c I_c`$ et le cardinal de $`\mathcal C_n`$.

## Complexités algorithmiques

On note $`c_f`$ le coût d'une évaluation d'une fonction $`f`$.

### Complexités algorithmiques de l'algorithme de propagation

#### Complexités en calculs de l'algorithme de propagation

Les résultats suivants se lisent en ligne ou hors ligne en fixant $`N_\eta = 1`$ ou non.

En dehors d'une session, les complexités en calcul sont :
- Tirage des $`\eta_i`$ et des $`\phi_{i,j}`$ : $`O(N_\eta N_\phi)`$
- Précalcul des transformations $`G_i`$ et $`T_{\eta_i}`$ : $`O(N_\eta)`$

À l'essai $`n`$, les complexités en calcul sont :
- Calcul de $`x'_{n,i}`$ : $`O(N_\eta)`$
- Repondération, log-sum-exp et $`ESS_i`$ : $`O(N_\eta N_\phi c_l)`$
- Chaque $`i`$ dégénéré donne lieu au rajeunissement :
    - Covariance, Cholesky et rééchantillonnage systématique : $`O(N_\phi)`$
    - Pas de Metropolis-Hastings : $`O(N_{MCMC} N_\phi (c_\Sigma + c_{p(\phi)} + n c_l))`$

On note $`D_n`$ le nombre d'indices $`i`$ dégénérés. En admettant que $`c_{p(\phi)}=O(c_\Sigma)=O(c_l)`$, le coût total de l'essai $`n`$ est
$`C_n = O\left(\left( N_\eta + D_n N_{MCMC}n\right)N_\phi c_l\right)`$

Quand une session totalise $`N`$ essais, le pire cas du coût correspond à $`D_n = N_\eta`$ d'où
$`\sum_n C_n = O(N_{MCMC} N_\eta N_\phi N^2 c_l)`$
Un cas plus réaliste est $`D_n = O(N_\eta/n)`$ d'où [justifier ou au moins renvoyer à la référence]
$`\sum_n C_n = O(N_{MCMC} N_\eta N_\phi N c_l)`$

Après le calcul des incertitudes, les complexités en calcul sont :
- Estimation d'un quantile : $`O(N_\eta N_\phi (c_f + \log\left( N_\eta N_\phi\right)))`$
- Estimation d'une intégrale contre $`f`$ : $`O(N_\eta N_\phi c_f)`$

#### Complexités en mémoire de l'algorithme de propagation

À chaque essai $`n`$, les complexités en mémoire sont :
- État : $`5N_\eta N_\phi`$ où 5 correspond à trois composantes de $`\phi`$ plus $`w`$ et $`\Lambda`$
- Historique des $`x'_{m,i}`$ : $`2nN_\eta`$
- Journal diagnostic : $`O(nN_\eta)`$
- Calcul de $`\Lambda^*`$ en traitant les $`i`$ par blocs de taille $`B`$ : $`O\left(N_\eta N_\phi + n N_\eta + B N_\phi n\right)`$

### Complexités algorithmiques de la procédure Psi

On note $`N_c = |\mathcal C_n| \le N_{dir} N_{rad}`$ le nombre de candidates à l'essai $`n`$.

#### Complexités en calculs de la procédure Psi

En début de session, les complexités en calcul sont :
- Vérification de $`g_0`$, calcul des $`e_{\theta_k}`$, des $`g_{\theta_k}`$ et des $`r^{max}_{\theta_k}`$ : $`O(N_{dir})`$
- Calcul des facteurs $`\kappa_l`$ : $`O(N_{rad})`$

À l'essai $`n`$, les complexités en calcul sont :
- Moyenne pondérée $`\bar \phi`$ et matrice $`\hat \Sigma`$ : $`O(N_\phi)`$
- Rayons estimés $`\hat \rho_k`$ : $`O(N_{dir})`$
- Calcul des $`V_{k,l}`$ et des $`x'_{k,l}`$ : $`O(N_{dir} N_{rad} c_T)`$
- Retrait de la référence et fusion des doublons par table de hachage sur les codes $`V_{k,l}`$ : $`O(N_{dir} N_{rad})`$ en moyenne
- Rééchantillonnage systématique si $`N_{Psi} < N_\phi`$ : $`O(N_\phi)`$
- Précalcul des $`\Sigma(\phi_j)^{-1}`$ : $`O(N_{Psi} c_\Sigma)`$
- Calcul des $`p_{j,c}`$ et des $`h(p_{j,c})`$ : $`O(N_c N_{Psi} (c_\psi + c_h))`$
- Calcul des $`\bar p_c`$ et des $`I_c`$ : $`O(N_c N_{Psi})`$
- Choix de la sonde : $`O(N_c)`$

En admettant que $`c_\psi = O(c_l)`$, $`c_h = O(c_l)`$ et $`c_\Sigma = O(c_l)`$, le coût de la procédure Psi à l'essai $`n`$ est
$`C^{Psi}_n = O\left(N_\phi + N_{dir} N_{rad} c_T + N_c N_{Psi} c_l\right)`$
En admettant que le dernier terme domine, on a $`C^{Psi}_n = O(N_{dir} N_{rad} N_{Psi} c_l)`$.

Quand une session totalise $`N`$ essais, on a donc
$`\sum_n C^{Psi}_n = O(N N_{dir} N_{rad} N_{Psi} c_l)`$

En ligne, on a $`N_\eta = 1`$. Le coût d'un essai complet, mise à jour en ligne puis procédure Psi, est alors
$`C_n + C^{Psi}_n = O\left(\left(N_\phi + D_n N_{MCMC} n N_\phi + N_{dir} N_{rad} N_{Psi}\right) c_l\right)`$ avec $`D_n \in \{0,1\}`$
Pour les premiers essais, la procédure Psi domine car $`N_{dir} N_{rad}`$ est grand devant $`N_{MCMC} n`$. Le rajeunissement domine ensuite quand $`n`$ est de l'ordre de $`N_{dir} N_{rad} N_{Psi} / (N_{MCMC} N_\phi)`$.

La sonde de l'essai $`n+1`$ dépend de la réponse $`r_n`$. La mise à jour et la procédure Psi doivent donc être exécutées entre la réponse et l'affichage suivant : leur somme fixe le temps d'attente de l'utilisateur.

#### Complexités en mémoire de la procédure Psi

En début de session, on stocke :
- Directions, $`g_{\theta_k}`$ et $`r^{max}_{\theta_k}`$ : $`O(N_{dir})`$
- Facteurs $`\kappa_l`$ : $`O(N_{rad})`$

À l'essai $`n`$, les complexités en mémoire sont :
- Candidates $`x'^{dem}_{k,l}`$, $`V_{k,l}`$, $`x'_{k,l}`$ et indicateur de troncature : $`O(N_{dir} N_{rad})`$
- Particules rééchantillonnées si $`N_{Psi} < N_\phi`$ : $`3N_{Psi}`$
- Inverses $`\Sigma(\phi_j)^{-1}`$ : $`3N_{Psi}`$ par symétrie
- Matrice des $`p_{j,c}`$ en traitant les candidates par blocs de taille $`B_{Psi}`$ : $`O(B_{Psi} N_{Psi})`$, et $`N_c N_{Psi}`$ sans découpage
- Valeurs $`\bar p_c`$ et $`I_c`$ : $`O(N_c)`$
- Journal de la procédure Psi : $`O(n)`$ sur la session

Le total est $`O(N_{dir} N_{rad} + B_{Psi} N_{Psi} + n)`$.

## Gestion des graines aléatoires

Le seul critère utile est la reproductibilité. Chaque session dispose d'une graine racine $`\zeta`$ codée sur 32 bits. Un numéro de réplique $`R`$ ne sert que pour les tirages de l'inférence hors ligne et peut aussi être changé.

### Dérivation des sous-graines

La sous-graine d'un flux est l'entier formé par les 128 premiers bits, bit de poids fort en premier, du SHA-256 du texte ASCII `SelfJND/1/<racine>/<usage>/<indices>` où :
- `1` est la version de la règle de dérivation décrite dans ce document
- les entiers sont écrits en base 10 sans zéro initial
- les indices sont séparés par `/`, dans l'ordre du tableau ci-dessous ; s'il n'y a pas d'indice, le texte s'arrête après l'usage, sans `/` final

### Liste des flux

Pour chaque flux, on donne l'usage suivi de l'indice ainsi que la description des tirages associés

- `quadrant` ; $`n`$ ; quadrant du motif
- `dots` ; $`n`$ ; centres des pastilles puis bruit de luminance
- `psi_particles` ; $`n`$ ; rééchantillonnage des $`N_{Psi}`$ particules
- `psi_choice` ; $`n`$ ; choix uniforme dans $`\mathcal C_n`$ et départage des égalités [attention, par convention on doit choisir un tri de C_n, par exemple ordre lexicographique]
- `online` ; aucun ; $`\phi_j`$ initiaux, rééchantillonnages, Metropolis-Hastings
- `eta` ; $`R`$, $`i`$ ; $`\eta_i`$ acceptés et rejetés
- `offline` ; $`R`$, $`i`$ ; $`\phi_{i,j}`$ initiaux, rééchantillonnages, Metropolis-Hastings
- `plot` ; aucun ; échantillon de $`(\eta,\phi)`$ dans la représentation graphique
- `simulated_response` ; $`n`$ ; réponse d'un observateur simulé [à venir pour les étapes de validation]

## Références

[à remplir, parler des travaux de Vos, Chopin, du CCT, etc.]
