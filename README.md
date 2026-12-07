# Stargate Props

Porte terrestre de bureau de **280 mm** avec **39 glyphes**, neuf chevrons et un écran rond de 8 pouces pour afficher l’horizon des événements. Le châssis reçoit la dalle Z82001-P40-ZC1 et sa carte HDMI au dos. Le capot s’ouvre en quatre parties et les câbles descendent dans le socle.

![Façade imprimable et dos de la porte ouvert](docs/assemblage.jpg)

| Pour… | Fichier |
|---|---|
| Imprimer en résine sur une **Form 4** | [STL segmentés préorientés](impression/Porte_SG1_Form4_STL.zip) · [Choix des pièces et préparation dans PreForm](docs/form4.md) |
| Imprimer les pièces du projet en filament | [STL à taille finale et notice de montage](impression/Porte_SG1_LCD_280_STL.zip) |
| Monter l’écran, la carte et la porte sur le socle | [Notice et visserie](docs/montage.md) · [Gabarit de perçage](docs/percage_socle.svg) |
| Utiliser la façade Gatebuilder avec la piste de 39 glyphes | [Préparation du kit d’origine](docs/gatebuilder.md) |
| Modifier le châssis ou mesurer les dégagements | [Assemblage STEP avec volumes d’encombrement](modele/Chassis_et_enveloppes.step) |
| Explorer la porte assemblée, son socle et le dos démontable | [Scène Blender](modele/Porte_SG1_ecran.blend) |

**Imprimer les exports à 100 %.** La façade autonome est comprise dans l’archive. Pour la variante Gatebuilder, le programme de préparation applique la réduction de 41,1 % aux fichiers de l’auteur et ajuste l’ouverture à Ø207 mm. Les deux options utilisent le même logement de vitre Ø243 mm.

## Reproduire les exports

L’assemblage mécanique est paramétré dans `cao/chassis.py` (CadQuery 2.7). Les deux variantes de façade se trouvent dans `cao/facade.scad` (OpenSCAD). Exemple depuis la racine du dépôt sous un shell POSIX, avec OpenSCAD installé.

```sh
python -m pip install cadquery==2.7.0 numpy scipy
python cao/chassis.py exports
for i in 0 1 2; do
  openscad --export-format binstl -D "secteur=$i" -o "exports/07_facade_13_glyphes_$((i+1)).stl" cao/facade.scad
  openscad --export-format binstl -D 'piece="piste_kit"' -D "secteur=$i" -o "exports/08_piste_kit_39_$((i+1)).stl" cao/facade.scad
done
python cao/verifier.py exports
```

Le STEP contient le châssis, les supports, les berceaux, le capot et les gabarits de composants. Blender réunit la façade, la baie d’écran et le socle de présentation. Les contrôles sont numériques ; l’essai sur le matériel réel reste à effectuer. [Sources et crédits](docs/credits.md)
