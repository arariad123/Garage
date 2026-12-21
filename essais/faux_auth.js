// Fausse authentification pour les essais (la vraie demande les serveurs de Google).
// Comptes : window.__comptes = {email: {uid, motDePasse}} ; l'état est gardé dans sessionStorage, comme une vraie session.
(function(){
  var COMPTES = window.__comptes || {
    'patron@essai.dz': {uid:'uidPatron', mdp:'secret1'},
    'magasin@essai.dz': {uid:'uidMagasin', mdp:'secret2'},
    'caisse@essai.dz': {uid:'uidCaisse', mdp:'secret3'}
  };
  var ecouteurs = [], courant = null;
  try { var s = sessionStorage.getItem('fauxAuth'); if (s) courant = JSON.parse(s); } catch(e){}
  function prevenir(){ setTimeout(function(){ ecouteurs.forEach(function(f){ f(courant); }); }, 30); }
  var auth = {
    get currentUser(){ return courant; },
    onAuthStateChanged: function(f){ ecouteurs.push(f); setTimeout(function(){ f(courant); }, 30); return function(){}; },
    signInWithEmailAndPassword: function(email, mdp){
      return new Promise(function(ok, ko){
        setTimeout(function(){
          var c = COMPTES[String(email).toLowerCase()];
          if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return ko({code:'auth/invalid-email'});
          if (!c || c.mdp !== mdp) return ko({code:'auth/invalid-credential'});
          courant = {uid:c.uid, email:String(email).toLowerCase()};
          try { sessionStorage.setItem('fauxAuth', JSON.stringify(courant)); } catch(e){}
          prevenir(); ok({user:courant});
        }, 40);
      });
    },
    signOut: function(){ courant = null; try { sessionStorage.removeItem('fauxAuth'); } catch(e){} prevenir(); return Promise.resolve(); },
    sendPasswordResetEmail: function(email){ window.__reinit = email; return Promise.resolve(); }
  };
  firebase.auth = function(){ return auth; };
})();
