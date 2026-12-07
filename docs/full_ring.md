# Anneau monobloc · Fortus 450mc

La pièce **01** réunit le bâti avant, le logement d’écran, le parement, les supports fixes des chevrons et les 39 glyphes. Le dos de la pièce est son plan d’impression. La fenêtre mesure Ø207 mm, le logement de vitre Ø243 mm et le diamètre extérieur Ø280 mm. Les STL sont en millimètres et s’importent dans GrabCAD Print à **100 %**.

## Quel jeu de pièces utiliser ?

| Variante | Corps fixe 01 | Où obtenir les STL |
|---|---|---|
| Gatebuilder, adaptée au kit SG‑1 | 1 secteur structurel électronique + 8 secteurs ordinaires, à 41,1 % de la taille des originaux, parement du kit et piste terrestre du projet. Corps nu de Ø280 × 24,36 mm, cabochons et trappe déposés. | Archive personnelle de l’assemblage ou génération locale depuis les STL originaux. |
| Façade autonome du projet | Même logement de dalle et même capot. Façade monobloc propre au projet, Ø280 × 19,55 mm, cabochons déposés. | [Archive imprimable](../impression/Porte_SG1_full_ring_STL.zip) |

Les éléments d’écran et les volumes électroniques ne sont pas inclus dans les pièces à imprimer. La maquette et les plans de la [version par secteurs](https://github.com/pigeonfou/Stargate_Props/tree/main) documentent le socle et l’implantation électrique.

## Ce qui s’ouvre

| Fichier | Quantité | Fonction et accès |
|---|---:|---|
| 01 Anneau fixe | 1 | Un seul solide. La piste de 39 glyphes est fixe, avec un pas de 360°/39. |
| 02 Cabochon | 9 | Un insert optique par chevron, extractible vers l’avant. Le puits arrière reçoit une LED de 3 mm. Une portée et un nez de centrage positionnent l’insert. |
| 03 Capot arrière | 1 | Les quatre anciens quartiers forment un seul couvercle ventilé. Les huit vis M3 × 30 permettent de le déposer. Encoche de sortie des câbles 52 × 20 mm. |
| 04 Support de carte | 1 | Les deux bras forment un étrier amovible. Quatre vis M3 × 8 le fixent. On retire l’étrier pour sortir la dalle. |
| 05 Bride de vitre | 4 | Déposer les quatre vis M3 × 8 et les brides pour retirer l’écran par le dos. Prévoir des patins souples ajustés sur le bord opaque du verre. |
| 06 et 07 Berceaux | 1 de chaque | Pieds de liaison au socle. Leurs perçages reprennent le [gabarit existant](percage_socle.svg). |
| 08 Trappe électronique (Gatebuilder) | 1 | Segment nº 6 à **160° horaires depuis le sommet**, en bas à droite vu de face, selon le schéma p. 3 du manuel V5. Ses deux ailes périphériques l’accompagnent pour dégager son trajet d’extraction. |

### Installation et entretien

1. Imprimer le corps 01 face décorée en haut et le capot 03 face extérieure à plat. Le fichier 04 tient d’un seul tenant sur la Fortus. Examiner les supports sous la lèvre avant et dans les ouvertures au tranchage. Éliminer les supports avant de présenter la vitre.
2. Présenter les cabochons avant peinture. Le jeu latéral nominal est de 0,25 mm par côté. Pour un effet lumineux, employer un insert translucide, masquer les fenêtres lumineuses et peindre les parties opaques. Ajuster la tenue sur le prototype avec une petite fixation réversible. L’alésage du nez fait Ø3,3 mm environ et le passage dans le corps Ø4,3 mm. Le câblage se fait capot arrière déposé.
3. Sur la variante Gatebuilder, monter la trappe 08 depuis l’avant. Deux vis M2 × 14 passent depuis l’arrière à travers le châssis, avec lamage pour les têtes, et prennent dans les avant-trous Ø1,64 de la trappe. Essayer le vissage dans le matériau choisi. Pour intervenir, déposer le capot et les deux vis, dégager le cabochon de ce secteur puis tirer la trappe vers l’avant. Le passage de câblage arrière rejoint son logement. Le chevron de ce secteur peut être laissé éteint comme dans le kit d’origine.
4. Mettre la dalle en place par le dos avec les prises en bas. La vitre nominale Ø241,16 conserve 0,92 mm de jeu radial dans son logement. Vérifier son centrage sur une mire affichée. Fixer les brides puis l’étrier de carte et ses entretoises nylon de 4 mm. Brancher, présenter les fiches dans l’encoche et refermer le capot. Voir également les [cotes des berceaux, du perçage du socle et de la carte](montage.md).

Le passage des câbles de la carte HDMI est distinct de la trappe électronique du kit. Les LED, la matière des inserts, leur retenue après peinture et le cheminement des fils sont à essayer sur le matériel réel.

## Régénérer la variante Gatebuilder

Utiliser Python 3.12 avec les dépendances ci-dessous. Récupérer les STL binaires du [kit de Gatebuilder](https://www.printables.com/model/1333011-stargate-sg-1-kit/files) et décompresser l’archive dans un dossier. Le programme utilise les coordonnées d’origine, y compris les décalages propres au secteur structurel principal et au pare-chocs électronique.

```sh
python -m pip install cadquery==2.7.0 manifold3d==3.5.5 numpy scipy
python cao/full_ring.py sortie_gatebuilder --gatebuilder "chemin/vers/les_STL_originaux"
python cao/verifier_full_ring.py sortie_gatebuilder
```

La sortie est directement à la taille de bureau. Un dossier de STL déjà redimensionnés pour l’ancienne version ne convient pas. Le programme recale les huit secteurs ordinaires à leur centre commun, positionne le secteur électronique, fusionne les parements et la piste, forme les sièges d’optique et ouvre les trajets de service. Les STL Gatebuilder sont diffusés par leur auteur. La branche publique contient la recette de cette fusion et les fichiers imprimables de la façade autonome. [Sources et crédits](credits.md)

Pour régénérer la façade autonome :

```sh
python cao/full_ring.py sortie_autonome
python cao/verifier_full_ring.py sortie_autonome
```

## Contrôles effectués

- Relecture des fichiers STL en simple précision et vérification d’une seule coque fermée, de l’orientation des triangles, des arêtes et des dimensions d’impression.
- Comparaison du corps avec les pièces de service et les enveloppes de la vitre, de la dalle, de la carte, des composants, de la nappe et des fiches. Contrôle du passage axial de la vitre après dépose des brides et de l’étrier.
- Contrôles d’interférence sur les neuf inserts à plusieurs positions d’extraction et, pour le kit, sur la course avant de la trappe jusqu’à 18 mm.
- Enveloppe numérique comparée à 406 × 355 × 406 mm. La géométrie a été vérifiée sur ordinateur. Le comportement des jeux, des vis et du support d’impression demande un essai sur la Fortus.
