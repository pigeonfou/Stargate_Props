# Porte de bureau SG-1 · Gatebuilder

Maquette de la porte terrestre avec un écran circulaire de 8,18 pouces, 39 glyphes et un chevron motorisé à midi. Le parement avant et le parement arrière sont issus des pièces correspondantes du kit Gatebuilder. La rampe à seize marches atteint le bord de l’image. La carte LCD, le Raspberry Pi Zero 2 et le servomoteur prennent place dans le socle à trappe inférieure.

| Livraison | Contenu |
|---|---|
| 01 · Form 4 | STL et STEP des pièces séparées et préorientées. La nomenclature indique les quantités. |
| 02 · Assemblé | STL de présentation, STEP multisolide en position de montage et gabarits séparés des composants. |
| 03 · Full | STL et STEP par sous-ensemble. Le dos et son cache sont fusionnés. Le palier, la trappe, les optiques et les organes du mouvement restent des pièces de montage distinctes. |

[STL et STEP publics du socle, du cache et des accessoires créés pour le projet](impression/Socle_cache_Form4_STL_STEP.zip) · [Montage et réglage](docs/montage.md) · [Sources, licence et composants](docs/credits.md)

## Régénérer les trois jeux

Télécharger les STL binaires originaux du kit, y compris les pièces arrière, les pièces électroniques et les sept composants de chevron. Le générateur utilise leurs coordonnées d’assemblage et applique le facteur **0,411** une seule fois. La piste de 39 glyphes est générée au pas de 360°/39 à partir des tracés conservés dans le dépôt. [Fichiers source de Gatebuilder](https://www.printables.com/model/1333011-stargate-sg-1-kit/files)

Depuis la racine du dépôt, avec Python 3.12 et un dossier de destination neuf :

```sh
python -m pip install manifold3d==3.5.5 numpy scipy
python cao/gatebuilder/realiser.py mes_stl_gatebuilder exports
python cao/gatebuilder/verifier_livraison.py exports
```

Pour vérifier également le nombre de solides reconnus par un second moteur CAO, installer `cadquery-ocp` et relancer le vérificateur avec `--ouvrir-step`.

Les STEP contiennent des solides B-rep fermés en millimètres. Les faces planes reproduisent la géométrie des maillages du kit et des adaptations. L’assemblage STEP conserve les noms des solides en position. Les fichiers d’origine de Gatebuilder sont diffusés par leur auteur. Les archives personnelles de fabrication comprennent les dérivés à taille finale.

La première version est un prototype numérique. L’ajustage après polymérisation, la course sous charge, le chemin de la nappe et la position des connecteurs sont à confirmer sur le matériel.
