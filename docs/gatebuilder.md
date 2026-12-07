# Utiliser la façade Gatebuilder avec l’écran

Cette variante associe les détails de la façade originale aux pièces 01 à 06 de notre châssis, à une fenêtre de Ø207 et à la piste terrestre de 39 glyphes (pièces 08). La variante 07 fournit une autre façade complète, immédiatement imprimable depuis l’archive du projet.

1. Télécharger le **Stargate SG-1 Kit** publié par Gatebuilder et décompresser les STL. Conserver le manuel V5 pour l’assemblage du parement avant. [Fichiers de l’auteur sur Printables](https://www.printables.com/model/1333011-stargate-sg-1-kit/files)
2. Sur un PC doté de Python 3 et NumPy, ouvrir un terminal dans le projet et indiquer les dossiers d’entrée et de sortie. Le dossier de sortie doit être vide et distinct des originaux.

   ```sh
   python -m pip install numpy
   python cao/preparer_kit.py "mes_stl_gatebuilder" "facade_pour_ecran"
   ```

3. Imprimer les pièces préparées à **100 %**. Le programme applique déjà le facteur de **0,411** sur les trois axes, oriente les pièces et ajuste le bord intérieur du segment *Front Exterior Ring Four*. L’ouverture nominale passe de 204,7 à 207 mm. La correction s’annule avant le rayon 104,72 mm pour préserver les portées d’assemblage. Le programme conserve les originaux dans leur dossier. Les noms des sorties indiquent les quantités. Pour les deux fichiers de pions, adapter le nombre de jeux aux besoins de la demi-façade.
4. Monter neuf secteurs structurels avant ordinaires et leur parement, avec neuf chevrons. Sur la piste, substituer les trois pièces 08 aux neuf arcs de symboles du kit. Placer le symbole de la Terre à 12 h. La piste occupe les rayons 109,90 à 120,93. Position de départ pour son dos plat : **3,05 mm en avant du plan arrière de la façade**. Présenter les trois secteurs à sec avant collage et caler localement sous la piste pour franchir les reliefs de la structure. Vérifier le jeu sous les pointes des chevrons. Les éléments d’éclairage du centre, le parement arrière et le module électronique du kit sont remplacés par notre écran et son châssis.
5. Araser à fleur tout pion dépassant du plan de collage arrière et vérifier l’appui contre le châssis. Continuer avec le [montage de l’écran](montage.md).

Le programme a été exécuté sur les 14 références STL binaires du kit d’origine. Les positions des tenons, l’ajustement des pions réduits et l’appui de la piste demandent un essai physique sur un secteur. Les pièces originales de Gatebuilder sont distribuées par leur auteur.
