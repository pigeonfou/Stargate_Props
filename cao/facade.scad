// Façade de notre modèle de bureau : face décorée vers +Z, dos plat à Z=0.
// Un secteur par impression. Les 3 secteurs contiennent chacun 13 glyphes.
include <glyphes.scad>
piece = "facade";                   // "facade" ou "piste_kit"
secteur = 0;                       // 0, 1, 2
jeu_angulaire = 0.045;             // degrés par extrémité
rayon_fenetre = 103.5;
rayon_externe = 140;
pas = 360/39;
function p(r,a) = [r*sin(a), r*cos(a)];
module arc(ri,ro,a,b,z,h) {
    n=max(2,ceil((b-a)/0.70));
    translate([0,0,z]) linear_extrude(h)
    polygon(concat([for(i=[0:n]) p(ro,a+(b-a)*i/n)],
                   [for(i=[n:-1:0]) p(ri,a+(b-a)*i/n)]));
}
module cartouche(i, r=113.1, z=2.95) {
    a=i*pas;
    rotate([0,0,-a]) translate([0,r,z]) linear_extrude(.70)
        scale([9.15,9.15]) polygon(points=glyphes[i][0],paths=glyphes[i][1]);
}
module chevron(a) {
    rotate([0,0,-a]) {
        translate([0,0,3.15]) linear_extrude(2.40) polygon([
          [-13.4,138.6],[13.4,138.6],[10.4,128.6],[4.3,120.4],
          [-4.3,120.4],[-10.4,128.6]]);
        translate([0,0,5.48]) linear_extrude(1.05) polygon([
          [-7.8,137.4],[7.8,137.4],[2.5,122.4],[-2.5,122.4]]);
        for(side=[-1,1], j=[0:3]) translate([0,0,5.48])
          linear_extrude(.45) polygon([for(pt=[[6.8+j*.9,126.8+j*2.7],
            [8.8+j*1.1,127.8+j*2.7],[8.65+j*1.1,128.6+j*2.7],
            [6.65+j*.9,127.6+j*2.7]]) [pt[0]*side,pt[1]]]);
    }
}
module facade(k) {
    centre = k*120;
    a=centre-60+jeu_angulaire;
    b=centre+60-jeu_angulaire;
    union() {
        arc(rayon_fenetre,rayon_externe,a,b,0,3);
        arc(rayon_fenetre+.1,105.6,a+.14,b-.14,2.9,1.3);
        arc(119.0,120.5,a+.14,b-.14,2.9,1.25);
        arc(137.8,139.75,a+.14,b-.14,2.9,1.55);
        for(j=[-6:6]){
            i=(k*13+j+39)%39;
            cartouche(i);
            t=centre+j*pas-pas/2;
            if(j>-6) arc(106.2,118.6,t-.17,t+.17,2.94,.76);
        }
        for(j=[0:23]) arc(121.3,137.6,centre-60+j*5+.20,centre-55+j*5-.20,2.93,1.15);
        for(j=[-1:1]) chevron(centre+j*40);
    }
}
// Piste rapportée à la place des neuf secteurs de symboles du kit tiers.
module piste_kit(k) {
    centre=k*120;
    a=centre-60+jeu_angulaire;
    b=centre+60-jeu_angulaire;
    union() {
        arc(109.90,120.93,a,b,0,1.22);
        for(j=[-6:6]){
            cartouche((k*13+j+39)%39,115.40,1.17);
            t=centre+j*pas-pas/2;
            if(j>-6) arc(110.3,120.45,t-.16,t+.16,1.16,.52);
        }
    }
}
// Tourner chaque arc de 120° en diagonale pour les plateaux de bureau.
sur_plateau = true;
rotate([0,0,sur_plateau ? 120*secteur+45 : 0])
    if(piece=="piste_kit") piste_kit(secteur); else facade(secteur);
