# Ring 00 — Programmation Java 3 (`ring00_java3`)

> *« La programmation orientée objet n'est pas l'art d'écrire des getters, mais l'art de concevoir des contrats solides. »*
> — UPEC L2 Informatique · S3 · Source : `fac_cmtm/Programmation_Java_3`

| Propriété | Valeur |
| :--- | :--- |
| **Ring** | `00` |
| **Module ID** | `ring00_java3` |
| **Langage / Toolchain** | Java 17 (`javac`, `java`) |
| **XP** | `1000 XP` |
| **Prérequis** | Aucun |
| **Barème** | `100 pts` obligatoires (`ex00`..`ex04`, 20 pts chacun) + `25 pts` bonus (`ex05`) |

---

## Consignes générales (Norme 42-L2)

1. Respectez **strictement** les noms de packages (`package ex00;` .. `package ex05;`), de classes, de records, d'interfaces et de méthodes demandés.
2. Toutes vos classes doivent compiler sans erreur avec `javac -Xlint:all` (Java 17).
3. Les classes métier ne doivent **jamais** afficher sur `System.out` ni partager d'état `static` mutable.
4. Validez toujours les préconditions **avant** de modifier l'état d'un objet (atomicité en cas d'exception).
5. Ne modifiez pas les signatures fournies dans les fichiers squelettes : remplacez simplement les `throw new UnsupportedOperationException("TODO");` par votre implémentation.
6. Utilisez `make` dans ce dossier pour compiler un ou tous les exercices (`make ex00`, `make all`, `make clean`).

---

## `ex00` — Héritage, Classes Abstraites & Interfaces (20 pts)

- **Dossier de rendu** : `ring00_java3/ex00/`
- **Fichiers attendus** : `Point.java`, `Redimensionnable.java`, `Forme.java`, `Cercle.java`, `Rectangle.java`
- **Référence cours** : TP1 (`Point`, `Forme`, `Cercle`, `Rectangle`)

### Spécifications

1. **`Point`** (`public final class Point`) — point 2D **immuable** :
   - `Point(double x, double y)` : stocke `x` et `y`.
   - `getX()`, `getY()`.
   - `deplacer(double dx, double dy)` : renvoie un **nouveau** `Point(x + dx, y + dy)` sans modifier `this`.
   - `distance(Point autre)` : distance euclidienne ; lève `IllegalArgumentException` si `autre == null`.
   - `equals(Object o)`, `hashCode()` cohérents, `toString()` au format `"(" + x + "," + y + ")"`.

2. **`Redimensionnable`** (`public interface Redimensionnable`) :
   - `void redimensionner(double facteur);`

3. **`Forme`** (`public abstract class Forme implements Redimensionnable`) :
   - Attribut `protected Point centre;`.
   - Constructeur `protected Forme(Point centre)` : lève `IllegalArgumentException` si `centre == null`.
   - `getCentre()`, `deplacer(double dx, double dy)` (remplace `centre` par `centre.deplacer(dx, dy)`).
   - Méthodes abstraites `double aire()` et `double perimetre()`.

4. **`Cercle`** (`public class Cercle extends Forme`) :
   - `Cercle(Point centre, double rayon)` : lève `IllegalArgumentException` si `centre == null` ou si `rayon <= 0` ou non fini (`!Double.isFinite(rayon)`).
   - `getRayon()`, `aire()` ($\pi r^2$), `perimetre()` ($2\pi r$).
   - `redimensionner(double facteur)` : lève `IllegalArgumentException` si `facteur <= 0` ou non fini, sinon multiplie `rayon` par `facteur`.
   - `equals`, `hashCode`, `toString`.

5. **`Rectangle`** (`public class Rectangle extends Forme`) :
   - `Rectangle(Point centre, double largeur, double hauteur)` : lève `IllegalArgumentException` si `centre == null` ou si une dimension est $\le 0$ ou non finie.
   - `getLargeur()`, `getHauteur()`, `aire()` ($l \times h$), `perimetre()` ($2(l + h)$).
   - `redimensionner(double facteur)` : valide `facteur > 0` et fini, puis multiplie `largeur` et `hauteur` par `facteur`.
   - `equals`, `hashCode`, `toString`.

---

## `ex01` — Généricité, Bornes & Wildcards PECS (20 pts)

- **Dossier de rendu** : `ring00_java3/ex01/`
- **Fichiers attendus** : `Boite.java`, `Entrepot.java`, `CollectionUtils.java`
- **Référence cours** : CM3 & TP2 (`Boite<T>`, `Entrepot<T>`)

### Spécifications

1. **`Boite<T>`** (`public class Boite<T> implements Comparable<Boite<T>>`) :
   - `Boite(T contenu, double poids)` : lève `IllegalArgumentException` si `contenu == null`, `poids <= 0` ou non fini.
   - `getContenu()`, `getPoids()`.
   - `compareTo(Boite<T> autre)` : lève `IllegalArgumentException` si `autre == null`, compare selon `poids` croissant (`Double.compare`).
   - `equals`, `hashCode`, `toString`.

2. **`Entrepot<T extends Comparable<T>>`** :
   - `ajouterBoite(Boite<T> boite)` : lève `IllegalArgumentException` si `boite == null`.
   - `getBoites()` : renvoie une liste **non modifiable** des boîtes (encapsulation défensive).
   - `poidsTotal()` : somme des poids des boîtes (`0.0` si vide).
   - `regrouperParContenu()` : renvoie une `Map<T, List<Boite<T>>>` regroupant les boîtes par contenu.
   - `boitePlusLourde()` : renvoie `Optional<Boite<T>>` (`Optional.empty()` si l'entrepôt est vide).
   - `trierParPoids(List<Boite<T>> liste)` : lève `IllegalArgumentException` si `liste == null`, trie `liste` sur place par poids croissant.

3. **`CollectionUtils`** (`public final class CollectionUtils`, utilitaire statique PECS) :
   - `<T> void copier(List<? extends T> source, List<? super T> destination)` : ajoute tous les éléments de `source` dans `destination`. Lève `IllegalArgumentException` si `source == null` ou `destination == null`.
   - `<T extends Comparable<? super T>> Optional<T> maximum(List<? extends T> elements)` : renvoie le maximum, ou `Optional.empty()` si vide. Lève `IllegalArgumentException` si `elements == null`.
   - `<T> List<T> filtrer(List<? extends T> source, Predicate<? super T> predicat)` : renvoie une nouvelle liste contenant les éléments satisfaisant `predicat`. Lève `IllegalArgumentException` si un argument est `null`.

---

## `ex02` — Java Moderne : `record`, `sealed interface` & `Optional` (20 pts)

- **Dossier de rendu** : `ring00_java3/ex02/`
- **Fichiers attendus** : `Expression.java`, `Evaluateur.java`
- **Référence cours** : TP5 & CM Conception (`record`, `sealed ... permits`, `Optional<T>`)

> **Note Java 17** : utilisez `instanceof` avec variables de motif (`if (expr instanceof Expression.Const c)`), qui est standard en Java 17 (le `switch` à motifs sur types scellés n'est standard qu'à partir de Java 21).

### Spécifications

1. **`Expression`** (`public sealed interface Expression permits Expression.Const, Expression.Add, Expression.Mul, Expression.Div`) :
   - `record Const(double valeur) implements Expression {}`
   - `record Add(Expression gauche, Expression droite) implements Expression` (constructeur compact : lève `IllegalArgumentException` si `gauche == null || droite == null`)
   - `record Mul(Expression gauche, Expression droite) implements Expression` (idem)
   - `record Div(Expression gauche, Expression droite) implements Expression` (idem)

2. **`Evaluateur`** (`public final class Evaluateur`) — toutes les méthodes lèvent `IllegalArgumentException` si `expr == null` :
   - `Optional<Double> eval(Expression expr)` :
     - `Const(v)` : `Optional.of(v)` si `Double.isFinite(v)`, sinon `Optional.empty()`.
     - `Add(g, d)` / `Mul(g, d)` : propage `Optional.empty()` si un sous-arbre échoue.
     - `Div(g, d)` : renvoie `Optional.empty()` si le diviseur vaut `0.0` (`Math.abs(vd) == 0.0`) ou si un sous-arbre échoue.
   - `int profondeur(Expression expr)` : `0` pour `Const`, `1 + max(profondeur(g), profondeur(d))` pour les opérations binaires.
   - `String formater(Expression expr)` : `String.valueOf(v)` pour `Const`, `"(" + g + " + " + d + ")"` (resp. `" * "`, `" / "`) pour les opérations.
   - `Expression simplifier(Expression expr)` : simplifie récursivement les enfants, puis applique les règles algébriques :
     - `x + 0` et `0 + x` $\to$ `x`
     - `x * 1` et `1 * x` $\to$ `x`
     - `x * 0` et `0 * x` $\to$ `Const(0.0)`
     - `x / 1` $\to$ `x`

---

## `ex03` — Exceptions Métier & `try-with-resources` (20 pts)

- **Dossier de rendu** : `ring00_java3/ex03/`
- **Fichiers attendus** : `TransactionException.java`, `SoldeInsuffisantException.java`, `JournalSession.java`, `CompteBancaire.java`
- **Référence cours** : CM5 Exceptions & TP4 « Médiathèque robuste »

### Spécifications

1. **`TransactionException`** : exception **contrôlée** (`extends Exception`), constructeurs `(String message)` et `(String message, Throwable cause)`.
2. **`SoldeInsuffisantException`** : exception **non contrôlée** (`extends RuntimeException`), stocke `soldeActuel` et `montantDemande` avec getters `getSoldeActuel()` et `getMontantDemande()`.
3. **`JournalSession`** (`implements AutoCloseable`) :
   - Ouverte à la création (`estOuverte() == true`).
   - `enregistrer(String message)` : lève `IllegalStateException` si la session est fermée, `IllegalArgumentException` si `message == null || message.isBlank()`.
   - `getEntrees()` : renvoie une copie/vue non modifiable des entrées enregistrées.
   - `close()` : ferme la session (`estOuverte() == false`), idempotente.
4. **`CompteBancaire`** :
   - `CompteBancaire(String titulaire, double soldeInitial)` : lève `IllegalArgumentException` si `titulaire == null || titulaire.isBlank()` ou `soldeInitial < 0` ou non fini.
   - `deposer(double montant)` : lève `IllegalArgumentException` si `montant <= 0` ou non fini.
   - `retirer(double montant)` : lève `IllegalArgumentException` si `montant <= 0` ou non fini ; lève `SoldeInsuffisantException` si `montant > solde` (**sans modifier le solde**).
   - `transfererVers(CompteBancaire destination, double montant) throws TransactionException` : lève `TransactionException` si `destination == null`, `destination == this`, ou `montant <= 0` / non fini ; sinon retire de `this` (peut lever `SoldeInsuffisantException` sans créditer `destination`) puis dépose sur `destination`.
   - `static void transfererAvecJournal(CompteBancaire source, CompteBancaire destination, double montant, JournalSession journal) throws TransactionException` : utilise **`try-with-resources`** sur `journal` afin que `journal.close()` soit **toujours** appelé (succès ou exception). Enregistre `"DEBUT"`, appelle `source.transfererVers(destination, montant)`, puis enregistre `"SUCCES"`. Si `source == null`, `destination == null` ou `journal == null` (ou si `journal` est déjà fermé), lève `TransactionException`.

---

## `ex04` — Streams, Lambdas & Collectors (20 pts)

- **Dossier de rendu** : `ring00_java3/ex04/`
- **Fichiers attendus** : `Etudiant.java`, `AnalyseEtudiants.java`
- **Référence cours** : CM Streams & TP5

### Spécifications

1. **`Etudiant`** (`public record Etudiant(String nom, String groupe, double moyenne, List<String> matieres)`) :
   - Constructeur compact : lève `IllegalArgumentException` si `nom` ou `groupe` est null/blank, si `moyenne < 0.0 || moyenne > 20.0 || !Double.isFinite(moyenne)`, ou si `matieres == null`. Copie défensive `matieres = List.copyOf(matieres)`.
2. **`AnalyseEtudiants`** (utiliser impérativement l'API **Streams** — toutes les méthodes lèvent `IllegalArgumentException` si `etudiants == null`) :
   - `nomsAdmisTries(List<Etudiant> etudiants)` : noms des étudiants ayant `moyenne >= 10.0`, triés par `moyenne` décroissante puis `nom` croissant.
   - `regrouperParGroupe(List<Etudiant> etudiants)` : `Map<String, List<Etudiant>>` via `Collectors.groupingBy`.
   - `moyenneParGroupe(List<Etudiant> etudiants)` : `Map<String, Double>` via `Collectors.averagingDouble`.
   - `majorDePromotion(List<Etudiant> etudiants)` : `Optional<Etudiant>` ayant la meilleure moyenne (en cas d'égalité, premier `nom` par ordre alphabétique).
   - `matieresUniquesTriees(List<Etudiant> etudiants)` : liste triée sans doublons de toutes les matières (`flatMap` + `distinct` + `sorted`).
   - `resumeAdmis(List<Etudiant> etudiants)` : noms des admis triés joints par `", "` (`""` si aucun).

---

## `ex05` — BONUS : Robot de Livraison SOLID (25 pts)

- **Dossier de rendu** : `ring00_java3/ex05/`
- **Fichiers attendus** : `Position.java`, `Direction.java`, `Action.java`, `ActionInvalideException.java`, `RobotLivraison.java`
- **Référence cours** : CM Conception & Projet S3 « Robot de livraison »

### Spécifications

1. **`Position`** : `record Position(int ligne, int colonne)` avec `Position deplacer(Direction dir)` (`IllegalArgumentException` si `dir == null`).
2. **`Direction`** : `enum Direction` (`NORD(-1, 0)`, `SUD(1, 0)`, `EST(0, 1)`, `OUEST(0, -1)`) avec `dLigne()` et `dColonne()`.
3. **`Action`** : `sealed interface Action permits Action.Deplacer, Action.Recharger, Action.Livrer` avec les 3 records imbriqués `Deplacer(Direction direction)`, `Recharger(int quantite)`, `Livrer(String colisId)`.
4. **`ActionInvalideException`** : exception contrôlée (`extends Exception`).
5. **`RobotLivraison`** (modèle pur, sans `System.out`, sans état `static`) :
   - `RobotLivraison(Position depart, int energieMax, int energieInitiale, int lignes, int colonnes)` : valide `depart != null`, `lignes > 0`, `colonnes > 0`, `depart` dans `[0, lignes) x [0, colonnes)`, `energieMax > 0`, `0 <= energieInitiale <= energieMax`, sinon `IllegalArgumentException`.
   - `getPosition()`, `getEnergie()`, `getEnergieMax()`, `getColisLivres()` (liste non modifiable).
   - `executer(Action action) throws ActionInvalideException` :
     - `action == null` $\to$ `ActionInvalideException`.
     - `Deplacer(dir)` : vérifie `dir != null`, `energie >= 1`, nouvelle position dans la grille ; déplace et consomme `1` d'énergie.
     - `Recharger(q)` : vérifie `q > 0` ; ajoute `q` plafonné à `energieMax`.
     - `Livrer(colisId)` : vérifie `colisId` non null/blank, non déjà livré, et `energie >= 2` ; consomme `2` d'énergie et ajoute `colisId` aux colis livrés.
   - `executerToutes(List<Action> actions) throws ActionInvalideException` : lève `ActionInvalideException` si `actions == null` ; exécute séquentiellement, renvoie le nombre d'actions exécutées.
   - `colisLivresTries()` : renvoie les identifiants des colis livrés triés par ordre alphabétique (via Stream).
