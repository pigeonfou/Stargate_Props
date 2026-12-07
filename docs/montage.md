# Montage de la porte avec écran circulaire

Toutes les cotes sont en millimètres. Les exports de ce projet sont prêts à imprimer à **100 %**. Le plan du socle de bureau a pour encombrement 300 × 180 × 40. Le centre de la porte est à 180 mm du bureau. Les indications gauche/droite et Q1 à Q4 ci-dessous correspondent à une vue depuis le dos. Q1 se situe en haut à droite, puis Q2 en haut à gauche, Q3 en bas à gauche et Q4 en bas à droite.

## Pièces à imprimer

| Préfixe STL | Pièce | Quantité | Utilisation |
|---|---|---:|---|
| 01 | Quartiers du châssis Q1 à Q4 | 1 de chaque | Support de la façade et logement de vitre |
| 02 | Éclisse | 4 | Raccord des quartiers |
| 03 | Bride | 4 | Retenue du verre sur patins souples |
| 04 | Support de carte G et D | 1 de chaque | Appuis isolants indépendants de la dalle |
| 05 | Quartiers du capot Q1 à Q4 | 1 de chaque | Dos démontable et ventilé |
| 06 | Berceaux G et D | 1 de chaque | Liaison entre l’anneau et le socle |
| 07 | Façade de bureau à 13 glyphes par secteur | 1 de chacun des 3 | Variante autonome |
| 08 | Piste de glyphes pour façade Gatebuilder | 1 de chacun des 3 | Variante Gatebuilder, avec ses propres pièces de façade |

Imprimer le tronc commun 01 à 06 et choisir **07 ou 08**. Les secteurs 07 portent déjà les glyphes. Les secteurs 08 forment uniquement la piste rapportée à la façade Gatebuilder. Pour cette dernière, suivre aussi [la préparation des STL du kit](gatebuilder.md).

Les STL sont orientés pour le tranchage. L’encombrement maximal dans le plan du plateau est de 176,2 × 176,2 mm, hors bordure d’adhérence. Centrer chaque fichier sur le plateau à l’import. Une buse de 0,4 mm convient pour le châssis. Pour conserver les traits fins des glyphes, privilégier une buse de 0,25 mm et vérifier les trajectoires dans l’aperçu du trancheur. Imprimer d’abord un secteur de façade et le quartier Q3 pour essayer le chant de la vitre et un berceau.

## Visserie et appuis

| Usage | Fourniture de départ |
|---|---|
| Quatre éclisses, quatre brides et deux supports de carte | 16 vis M3 × 8 à tête basse |
| Capot | 8 vis M3 × 30 |
| Berceaux sur l’anneau | 2 vis M3 × 14 aux positions X = ±49 et 2 vis M3 × 20 à X = ±62 |
| Berceaux sur un plateau de 6 mm | 4 vis M3 × 12 par le dessous, avec rondelles |
| Carte contrôleur | 4 vis M2 à longueur choisie sur la carte reçue, entretoises nylon de 4 mm, rondelles isolantes larges et écrous bas |
| Vitre et façade | 3 à 4 cales de centrage, ruban mousse fin sur la portée avant, 4 patins arrière ajustés et colle adaptée au plastique de la façade |

Les avant-trous M3 imprimés font Ø2,6 mm. Les préparer sur un essai du même matériau avant le montage. Sur les supports de carte, utiliser des rondelles de diamètre extérieur ≥ 8 mm pour couvrir les lumières de réglage.

## Assemblage

1. Poser les quatre quartiers du châssis face plane sur une surface de référence. Fermer les joints avec les quatre éclisses côté dos. Vérifier la planéité et l’ouverture de Ø207. Assembler la façade choisie, placer son chevron supérieur à 12 h, centrer l’ouverture, puis la fixer par petites plages de colle sur le côté plat du châssis. Garder la portée de l’écran propre.
2. Préparer le socle avant d’installer la vitre. Pour le plateau de profondeur 180, placer le plan de jonction façade/châssis à **128 mm du bord avant**. Les quatre perçages de plateau Ø3,4 sont à **X = ±57**, à **125 et 158 mm du bord avant**. Le passage de câbles mesure **52 × 20** et s’étend entre 142 et 162 mm du bord avant. Percer aussi une sortie à l’arrière du socle selon les câbles utilisés. Le [gabarit à taille réelle](percage_socle.svg) donne les quatre centres et la découpe.
3. Visser chaque berceau sur le châssis depuis sa face inférieure, puis fixer les berceaux sur le plateau. Laisser libre l’ouverture centrale à six heures.
4. Mettre des appuis souples d’environ 0,5 mm sur le bord opaque de la portée avant. Présenter l’écran depuis l’arrière. Orienter le kit complet pour que les prises sortent en bas. Le logement Ø243 autour de la vitre nominale Ø241,16 donne 0,92 mm de jeu radial. Centrer avec des cales souples ajustées et un motif blanc affiché. La zone active Ø208,01 déborde de 0,505 mm par côté une fois centrée.
5. Poser les quatre brides à l’arrière. Leurs patins portent sur le bord opaque du verre, entre les rayons 115 et 119 mm. Mesurer la distance entre chaque bride et le verre et ajuster son patin pour le mettre en contact léger. Les vis plaquent les brides sur le châssis. Elles ne doivent exercer aucune flexion sur le verre. Garder les patins, leurs adhésifs et toute vis hors de la nappe et de la tôle centrale.
6. Fixer les supports de carte sur leurs deux ancrages chacun. Présenter la carte, prises en bas, dans sa position naturelle sur la nappe. L’entraxe nominal du support est de **49 × 85,5**. Les lumières de **11,2 × 5** permettent de rattraper les cotes estimées sur la photo. Vérifier les quatre trous sur la carte reçue avant de la visser sur les entretoises de 4 mm. Les supports se retouchent indépendamment de la porte dans le fichier CAO.
7. Poser les câbles branchés dans l’échancrure inférieure du capot, de **52 mm de large × 20 mm de haut**, puis les faire descendre dans le socle sans effort sur la carte. Vérifier les connecteurs et leur rayon de courbure. Fixer les quatre quartiers du capot. Les huit vis restent accessibles pour le démontage.

## Vérification dimensionnelle

Le modèle réserve jusqu’à 7,8 mm pour le module LCD en profondeur. Le plan de pose de la carte se trouve à 21,6 mm de la jonction façade/châssis, le dessous du toit à 36 mm. L’enveloppe simulée des composants culmine à 33,2 mm, soit 2,8 mm de garde. Les fiches disposent d’un volume de contrôle de 44 × 31 × 15 mm. Le diamètre extérieur du châssis est de 280 mm. Le plancher, la vitre et la carte sont indépendants du capot.

Les 20 pièces mécaniques en position montée ont été comparées entre elles et avec six volumes de contrôle, soit 310 comparaisons. Les 20 STL distincts des deux variantes ont été contrôlés pour la fermeture, l’orientation et la continuité du maillage. Le kit écran/carte est supposé fonctionnel. La hauteur réelle des composants, la position exacte des fixations de carte, l’épaisseur des patins et la forme des fiches restent à vérifier sur l’exemplaire reçu. Aucun montage physique n’a été réalisé.
