# Porte Ø280 sur Formlabs Form 4

La porte se monte autour d’une fenêtre de Ø207 mm. Les quatre quartiers du châssis et les quatre quartiers du capot restent indépendants. Les secteurs de glyphes s’impriment inclinés. Les STL de cette édition sont en millimètres, à leur taille finale. Le ZIP contient les orientations de départ et les dimensions par pièce dans `encombrements.csv`.

## Pièces à choisir

| Montage | Dossiers STL à imprimer |
|---|---|
| Façade autonome | `01_chassis_commun` + `02_facade_autonome`. Les trois secteurs portent déjà les glyphes et les chevrons. |
| Façade détaillée Gatebuilder | `01_chassis_commun` + `03_piste_pour_Gatebuilder` + `04_facade_Gatebuilder`. Le quatrième dossier est fourni dans l’archive personnelle ou généré depuis les originaux. |

Imprimer chaque quartier Q1 à Q4 une fois, quatre éclisses et quatre brides. Les supports de carte et les berceaux vont par paire G/D. Chaque secteur de glyphes s’imprime une fois. Le CSV indique les quantités individuelles.

Sur la version Gatebuilder Form 4, huit secteurs structurels ordinaires et un secteur électronique composent l’anneau avant. Les pièces *Front Exterior Ring One* et *Four* se montent en huit exemplaires, avec un pare-chocs et un bord intérieur spécifiques au secteur électronique. Les autres pièces de parement suivent les quantités du CSV. Pour les deux fichiers de pions, la quantité désigne un jeu. Le secteur électronique est le sixième, à 160° dans le sens horaire depuis le sommet vu de face. Présenter les pièces à sec avec la piste de glyphes et le châssis LCD avant le collage. Les STL de cette archive intègrent déjà la réduction du kit à 41,1 %. Sur les deux secteurs structurels et les parements Two et Three, la préparation réunit les coques au contact, ferme les cavités entièrement encloses et conserve les ouvertures de montage.

## Préparer le premier tirage

1. Dans PreForm, sélectionner **Form 4**, la résine réellement chargée et son épaisseur de couche. Importer à **100 %** en millimètres en conservant l’orientation du STL. Centrer la pièce. Commencer par un **quartier de châssis Q3**, son **berceau** et **un secteur de la façade ou de la piste choisie**.
2. Générer les supports et le radeau dans cette orientation. Sur les glyphes et chevrons, placer les points de contact au dos et sur les chants accessibles. Sur le châssis, dégager la portée de vitre, les joints de quartiers et les avant-trous. Sur le capot, placer les contacts à l’intérieur dans la mesure du possible.
3. Vérifier l’encombrement de chaque radeau, les zones sans support, les minima et les éventuelles cuvettes dans l’aperçu en couches. Les maillages ont été mesurés individuellement dans une enveloppe de **184 × 109 × 190 mm**, à l’intérieur des **200 × 125 × 210 mm** de la Form 4. Cela réserve au moins 8 mm à chaque bord du plateau pour une pièce centrée et 20 mm au total en hauteur. Les supports dépendent de la résine et de leur implantation. C’est le projet tranché dans PreForm qui confirme le tirage.
4. Après lavage et post-polymérisation selon la fiche de la résine, vérifier l’appui du berceau, l’engagement d’une vis dans l’avant-trou M3 et l’appui de la vitre sur le quartier avec son patin. Contrôler ensuite les quatre quartiers assemblés sur une surface plane avant la pose définitive de la dalle. [Montage, jeux et visserie](montage.md)

Pour régénérer les orientations depuis la racine du dépôt, installer NumPy et SciPy puis exécuter `python cao/preparer_form4.py autonome.zip`. Pour l’archive personnelle avec les pièces Gatebuilder, installer également `manifold3d==3.5.5` puis utiliser `python cao/preparer_form4.py porte_gatebuilder.zip --gatebuilder "dossier des STL originaux"`. [Origine du kit](credits.md)

[Caractéristiques de la Form 4](https://formlabs.com/fr/support/What-is-the-largest-part-I-can-print-on-a-Formlabs-printer/) · [PreForm](https://formlabs.com/software/preform/)
