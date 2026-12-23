# Jeu de données commun aux essais et aux aperçus de la version 2.0 : fournisseurs, clients, bons validés, factures émises.
SEMER20 = """()=>{ var dt=today();
  var f1={id:nouvelId(),nom:'EURL PIÈCES DU SUD'}, f2={id:nouvelId(),nom:'SARL AUTO OUARGLA'}; fournisseurs.push(f1,f2);
  var c1={id:nouvelId(),nom:'TRANSPORT BENALI'}, c2={id:nouvelId(),nom:'SARL SAHARA LOGISTIQUE'}; clients.push(c1,c2);
  function ligne(m){return [{produitId:null,designation:'PIÈCES DIVERSES',refFab:'',marque:'',qte:1,pu:m,total:m,impactStock:false}];}
  [[f1,84000,'valide'],[f2,36500,'valide'],[f1,12900,'valide'],[f2,5000,'brouillon']].forEach(function(x,i){
    bonsReception.push({id:nouvelId(),numero:'BR-000'+(i+1)+'/26',date:dt,fournisseurId:x[0].id,fournisseurNom:x[0].nom,refBC:'',tva:0,avecTva:false,notes:'',
      lignes:ligne(x[1]),totalHT:x[1],totalTVA:0,totalTTC:x[1],statut:x[2],montantPaye:0}); });
  [[c1,18500,'valide'],[c2,7200,'valide'],[c1,3000,'brouillon']].forEach(function(x,i){
    bonsLivraison.push({id:nouvelId(),numero:'BL-000'+(i+1)+'/26',date:dt,clientId:x[0].id,clientNom:x[0].nom,vehiculeId:null,vehiculeInfo:'',tva:0,avecTva:false,notes:'',
      lignes:[{designation:'VIDANGE COMPLÈTE',qte:1,pu:x[1],total:x[1],remise:0}],totalHT:x[1],totalTVA:0,totalTTC:x[1],statut:x[2]}); });
  [[c2,45000,'emise'],[c1,9800,'emise'],[c1,2500,'brouillon']].forEach(function(x,i){
    factures.push({id:nouvelId(),numero:'FAC-000'+(i+1)+'/26',date:dt,clientId:x[0].id,clientNom:x[0].nom,blsIds:[],tva:0,avecTva:false,avecRG:false,pctRG:0,montantRG:0,notes:'',
      lignes:[{designation:'RÉPARATION',qte:1,pu:x[1],total:x[1]}],totalHT:x[1],totalTVA:0,totalTTC:x[1],netAPayer:x[1],especes:false,timbre:0,statut:x[2],montantPaye:0,paiements:[]}); });
  sauvegarder(); }"""
