# Paramètres et notations du projet SelfJND

Pour chaque paramètre, on donne sa notation mathématique LaTeX utilisée dans [`specification.md`](specification.md), sa notation dans Python, l'espace auquel il appartient, l'unité s'il y en a une, le niveau du paramètre et si le choix du niveau est définitif, le prior

## Niveau d'un paramètre incertain

Pour réduire les calculs et accélérer la convergence de l'inférence, on classe les paramètres incertains en trois niveaux d'importance.

- A : Inféré conjointement dans la vraisemblance, mis à jour par les essais de l'utilisateur
- B : Tiré dans son a priori, mais sans mise à jour
- C : Fixé et documenté

Dans le code source du logiciel, les paramètres de niveau C sont vus comme des paramètres de niveau B dont la loi a priori est une masse de Dirac.

## Paramètres incertains

Tous les paramètres de cette section sont des paramètres qui méritent d'être au niveau A ou B dans un monde où le temps de calcul est nul et où l'utilisateur peut faire une infinité d'essais.

### Couleur de référence

Composantes de la couleur de référence : $`V_R^{ref}`$ `value_red_reference`, $`V_G^{ref}`$ `value_green_reference` et $`V_B^{ref}`$ `value_blue_reference` des entiers entre 0 et 255, niveau C [définitif] ; [valeur par défaut (186;186;186)]

### Profil écran

Primaires dans le diagramme xy CIE1931, niveau B [définitif]
- Canal rouge : $`x_R`$ `x_red` et $`y_R`$ `y_red`
- Canal vert : $`x_G`$ `x_green` et $`y_G`$ `y_green`
- Canal bleu : $`x_B`$ `x_blue` et $`y_B`$ `y_blue`
- Point blanc : $`x_W`$ `x_white` et $`y_W`$ `y_white`

Gammas, strictement positifs, niveau B [définitif]
- Canal rouge : $`\gamma_R`$ `gamma_red`
- Canal vert : $`\gamma_G`$ `gamma_green`
- Canal bleu : $`\gamma_B`$ `gamma_blue`

Luminance, niveau B [peut-être C si ça n'influence pas trop l'incertitude des quantités d'intérêt]
- Luminance du blanc : $`L_{blanc}`$ `luminance_white`, strictement positif, en cd/m2 ; attention, dans le modèle, ce paramètre n'intervient pas dans la vraisemblance.
- Contraste blanc/noir : $`C_{blanc/noir}`$ `contrast_white_black`, strictement plus grand que 1

Géométrie, niveau C [définitif]
- Résolution de l'écran : $`resolution`$ `resolution`, strictement positif, en (px physiques)/cm

[Il manque tous les priors à définir, dépend de si la mesure vient d'une caractérisation, de l'EDID, etc. Par défaut on peut partir sur gamma = 2.2, sRGB, D65, luminance blanc à 200cd/m2 et contraste 1000, résolution 56 px/cm]

### Profil utilisateur

Paramètre du plan d'isoluminance individuel : $`a`$ `a_isoluminance`, strictement positif, niveau B [peut-être C mais il faut de bonnes raisons], [manque le prior, valeur par défaut 1]

Distance à l'écran : $`distance`$ `distance`, strictement positif, en cm, niveau C [définitif], [valeur par défaut 57 cm ?]

### Paramètres psychophysiques

Taux de lapse : $`\lambda`$ `lapse_rate`, dans $`]0,3/4[`$, niveau B [peut-être niveau A, mais il faut faire un Psi marginal], [manque le prior, par défaut 0.02 ?]  
Pente de la fonction psychométrique : $`\beta`$ `slope`, strictement positif, niveau B [peut-être niveau C], [manque le prior, par défaut 2 ?]

### Paramètres de l'ellipse

On suppose les paramètres de l'ellipse indépendants au prior.

Paramètre de taille : $`s`$ `s_ellipse`, réel, niveau A [définitif], [prior à définir sur des données réelles ; \mathcal N(\ln 0.006;0.7^2) par défaut]

Paramètre géométrique 1 : $`u`$ `u_ellipse`, réel, niveau A [définitif], [prior à définir, par défaut \mathcal N(0;0.6^2)]

Paramètre géométrique 2 : $`v`$ `v_ellipse`, réel, niveau A [définitif], [prior à définir, par défaut \mathcal N(0;0.6^2)]

## Paramètres certains

Les paramètres de cette section ne doivent pas être confondus avec des paramètres de niveau C. Ce sont des paramètres fixés à l'avance, sans incertitude, et ne dépendent pas des limites de la machine et de l'utilisateur.

### Paramètres de l'espace colorimétrique

Constante de normalisation sur l'axe $`L-M`$ individuel : $`k_{L-M}`$ `k_LM`, strictement positif [à définir, peut-être 1]  
Constante de normalisation sur l'axe $`S`$ individuel : $`k_S`$ `k_S`, strictement positif [à définir, peut-être 0.1]  
Constante de normalisation sur l'axe de luminance individuel : $`k_{lum}`$ `k_lum`, strictement positif [à définir, peut-être 1]

### Géométrie des plaquettes

Diamètre du disque : $`D_{disque}`$ `disk_diameter`, strictement positif, en degrés [4 par défaut]

Rayon intérieur du motif : $`\rho_{int}`$ `ring_inner_radius`, dans $`]0,1[`$ [0.4 par défaut]

Rayon extérieur du motif : $`\rho_{ext}`$ `ring_outer_radius`, dans $`]\rho_{int},1[`$ [0.8 par défaut]

Diamètre minimal des pastilles : $`D_{min}`$ `dot_diameter_min`, strictement positif, en degrés [0.08 par défaut]

Diamètre maximal des pastilles : $`D_{max}`$ `dot_diameter_max`, supérieur ou égal à $`D_{min}`$, en degrés [0.25 par défaut]

Écart minimal entre deux pastilles, et entre une pastille et le bord du disque : $`e_{min}`$ `dot_gap_min`, positif, en degrés [0.02 par défaut]

Nombre de tirages de centres par plaquette, y compris les tirages rejetés : $`N_{tirages}`$ `dot_n_attempts`, entier strictement positif [10000 par défaut]

Épaisseur du liseré : $`e_{lis}`$ `border_width`, strictement positif, en degrés [0.05 par défaut]

Luminance du liseré relative à celle de la couleur de référence : $`q_{lis}`$ `border_luminance_ratio`, dans $`]0,1[`$ [0.8 par défaut]

### Déroulement d'un essai

Durée d'adaptation à la couleur de référence, au lancement et à la reprise d'une session : $`t_{adapt}`$ `adaptation_duration`, strictement positif, en s [60 par défaut]

Durée maximale d'affichage d'une plaquette : $`t_{aff}`$ `max_display_duration`, strictement positif, en s [8 par défaut]

Durée minimale entre une réponse et l'apparition de la plaquette suivante : $`t_{int}`$ `min_response_onset_interval`, strictement positif, en s [0.5 par défaut]

## Paramètres numériques

Bruit de luminance : $`A`$ `noise_amplitude`, positif [à définir, à relier à la marge au bord du gamut $`\mu`$, par défaut 0.1]

Nombre de tirages de $`\eta`$ hors ligne : $`N_\eta`$ `n_eta`, entier strictement positif [à définir, de l'ordre de 1000]

Nombre de particules par tirage de $`\eta`$ : $`N_\phi`$ `n_phi`, entier strictement positif [à définir, de l'ordre de 500 hors ligne et 1000 en ligne]

Taux seuil de l'ESS : $`\tau_{ESS}`$ `ess_threshold_ratio`, réel dans $`]0,1]`$ [à définir, typiquement 0.5]

Nombre de pas de Metropolis-Hastings par déplacement : $`N_{MCMC}`$ `n_mcmc_steps`, entier strictement positif [à définir, de l'ordre de 5]

Facteur d'échelle de la covariance de proposition : $`c_{prop}`$ `proposal_scale`, strictement positif [à définir, typiquement 2.38^2/3 pour la dimension 3]

Régularisation de la covariance de proposition : $`\delta`$ `covariance_jitter`, positif [à définir, de l'ordre de 1e-8]

Nombre de directions candidates : $`N_{dir}`$ `psi_n_directions`, entier strictement positif [à définir, de l'ordre de 24]

Nombre de rayons candidats par direction : $`N_{rad}`$ `psi_n_radii`, entier strictement positif [à définir, de l'ordre de 12]

Facteur de rayon minimal : $`\kappa_{min}`$ `psi_radius_factor_min`, strictement positif [à définir, de l'ordre de 0.25]

Facteur de rayon maximal : $`\kappa_{max}`$ `psi_radius_factor_max`, strictement plus grand que $`\kappa_{min}`$ [à définir, de l'ordre de 4]

Marge de gamut : $`\mu`$ `psi_gamut_margin`, dans $`[0,1/2[`$ [à définir, à relier à l'amplitude du bruit $`A`$, par défaut 0.1]

Nombre de particules pour le calcul de Psi : $`N_{Psi}`$ `psi_n_particles`, entier entre 1 et $`N_\phi`$ [à définir, par défaut $`N_\phi`$]

Taux de sondes aléatoires : $`p_{alea}`$ `psi_random_probe_rate`, réel dans $`[0,1]`$ [à définir, de l'ordre de 0.1]

Nombre d'essais initiaux où la sonde doit être aléatoire : $`N_{init}`$ `psi_n_initial_random`, entier positif [à définir, peut-être 0]

Graine racine : $`\zeta`$ `root_seed`, entier dans $`[0,2^{32}-1]`$

Numéro de réplique : $`R`$ `replicate_index`, entier positif, 0 par défaut
