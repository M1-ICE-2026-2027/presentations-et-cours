# Agilité, XP, TDD et TAD : cours à partir des boucles bookai-python

Ce cours est écrit après coup, à partir d'une journée de travail sur le dépôt
[bookai-python](https://github.com/M1-ICE-2026-2027/bookai-python) (9 décembre 2026).
Une partie théorique (agilité, XP, TDD contre TAD) précède le récit de trois boucles de développement.
Chaque boucle a donné une branche et une pull request.

## Plan

1. L'agilité vue depuis le code
2. Extreme Programming, relu à l'heure de l'agentic coding
3. Les systèmes de types, de la théorie à pyright
4. TDD et TAD
5. Les boucles bookai-python
6. Livrer : worktrees, PR empilées, CI
7. À retenir
8. Exercices

## 1 - L'agilité vue depuis le code

### Le manifeste

Le Manifeste pour le développement agile date de février 2001. Dix-sept personnes l'ont signé.
Il énonce quatre valeurs :

- les individus et leurs interactions plus que les processus et les outils ;
- un logiciel qui fonctionne plus qu'une documentation exhaustive ;
- la collaboration avec le client plus que la négociation contractuelle ;
- l'adaptation au changement plus que le suivi d'un plan.

Il ajoute douze principes. Pour un cours centré sur le code, le tableau ci-dessous relie chacun à son effet sur le code.

### Les douze principes (traduction libre) et leur effet sur le code

| # | Principe | Effet sur le code |
|---|----------|-------------------|
| 1 | Satisfaire le client par des livraisons précoces et continues de logiciel utile | Branches courtes, PR petites |
| 2 | Accueillir le changement, même tard | Les tests protègent contre la régression quand une règle change |
| 3 | Livrer fréquemment, de quelques semaines à quelques mois | Intégration continue, build vert en permanence |
| 4 | Métier et développeurs travaillent ensemble chaque jour | Les décisions de règle (taxe, arrondi, prix) viennent du métier |
| 5 | Bâtir autour de personnes motivées et leur faire confiance | Autonomie de l'équipe sur ses outils |
| 6 | La conversation en face à face est le moyen le plus efficace | Pair programming, revue de code |
| 7 | Le logiciel qui fonctionne est la mesure principale d'avancement | Un test vert vaut plus qu'un document |
| 8 | Un rythme de développement soutenable | Pas de dette cachée, pas de course de dernière minute |
| 9 | Une attention continue à l'excellence technique et à la bonne conception | Clean code, refactoring, patterns |
| 10 | La simplicité, art de maximiser le travail non fait | Écrire le code minimal qui fait passer le test |
| 11 | Les meilleures architectures émergent d'équipes auto-organisées | Architecture émergente, décidée au fil des boucles |
| 12 | À intervalles réguliers, l'équipe réfléchit à comment s'améliorer | Rétrospective, règles de lint ajoutées au projet |

Les principes 2, 3, 7, 9 et 10 forment le cœur technique. Ils supposent des tests automatisés, une conception simple et une intégration fréquente.

### Les signataires et le code

La liste des signataires comporte beaucoup de figures du développement logiciel :
Kent Beck, Mike Beedle, Arie van Bennekum, Alistair Cockburn, Ward Cunningham, Martin Fowler,
James Grenning, Jim Highsmith, Andrew Hunt, Ron Jeffries, Jon Kern, Brian Marick,
Robert C. Martin (Uncle Bob), Steve Mellor, Ken Schwaber, Jeff Sutherland et Dave Thomas.

| Personne | Apport technique |
|----------|------------------|
| Kent Beck | Extreme Programming, TDD (*Test-Driven Development: By Example*, 2002) |
| Martin Fowler | Refactoring (1999), patterns d'architecture applicative |
| Robert C. Martin | Clean Code (2008), Clean Architecture, les trois lois du TDD |
| Ward Cunningham | Le wiki, la métaphore de la dette technique |
| Andrew Hunt et Dave Thomas | *The Pragmatic Programmer* |
| James Grenning | TDD appliqué au code embarqué |
| Ron Jeffries | *Extreme Programming Installed* |

Beck, Fowler et Martin défendent depuis les années 1990 la même idée : l'agilité repose sur la discipline technique.
Les tests d'abord, le code propre, les patterns et l'architecture sont les outils qui rendent le changement bon marché.
Sans eux, accueillir le changement (principe 2) reste un vœu.

## 2 - Extreme Programming, relu à l'heure de l'agentic coding

Kent Beck publie *Extreme Programming Explained* en 1999. XP pousse les bonnes pratiques à l'extrême :
si les revues de code sont utiles, on les fait en continu (pair programming) ; si les tests sont utiles, on les écrit avant le code.

### Les cinq valeurs

Communication, simplicité, retour d'information (feedback), courage, respect.

### Les douze pratiques d'origine, relues avec un agent

| Pratique XP | Version agentic coding | Exemple dans bookai-python |
|-------------|------------------------|----------------------------|
| Test-first (testing) | Le test écrit d'abord est la spécification donnée à l'agent | `test_library_member.py` écrit avant `calculator()` |
| Pair programming | L'humain décide, l'agent propose et exécute | Choix d'arrondi, choix du prix (voir boucle 1) |
| Intégration continue | La CI est le vérificateur indépendant | Jobs lint, test (3.12 et 3.13) et build |
| Petites livraisons | Une PR par intention | Trois PR : #15, #16, #17 |
| Conception simple | Demander le code minimal | `prix_du_livre` : une courte fonction, sans abstraction ajoutée |
| Refactoring | L'agent nettoie sous la protection de tests verts | Le `if/else` réduit à une ligne |
| Propriété collective du code | L'agent touche à tout fichier, les tests gardent le périmètre | `calculator()` modifié sans casser `prix_avec_remise()` |
| Standard de code | Des règles exécutables (ruff, pyright strict) | Règles `SIM`, `RET`, `ANN` dans `pyproject.toml` |
| Planning game | L'humain écrit l'intention, découpée en petites tâches | « Branche prix_du_livre sur calculator() » |
| Client sur site | L'humain tranche les règles métier | Taxe voulue, arrondi au centime, prix à 2 EUR |
| Métaphore | Un vocabulaire partagé, écrit dans `CLAUDE.md` | Noms français du domaine : `taxe`, `prix_du_livre` |
| Semaine de 40 heures | Rythme soutenable : PR petites, relisibles | Un seul sujet par PR |

Un agent écrit du code vite. La vitesse déplace le goulot vers la vérification.
Les pratiques XP fournissent cette vérification : tests, CI, standards exécutables, petites étapes.

## 3 - Les systèmes de types, de la théorie à pyright

Le code de la journée est en Python, un langage à typage dynamique.
Nous y avons pourtant ajouté `pyright` en mode strict, et il a servi de filet.
Pour comprendre ce qu'il apporte, il faut regarder ce qu'est un système de types.

### Ce qu'un système de types apporte

Un type est une classe de valeurs et d'opérations permises sur elles.
Un système de types est un vérificateur qui rejette les programmes où une opération reçoit une valeur d'une autre classe que celle attendue.
Il apporte :

- **Une détection d'erreurs précoce.** L'erreur apparaît à l'édition ou en CI, pas chez l'utilisateur.
- **Une documentation vérifiée.** Une signature `-> Decimal` ne peut pas devenir fausse sans qu'un outil le signale.
- **Un support de refactoring.** Changer un type fait apparaître tous les appelants à adapter.
- **Un espace de conception.** Les types expriment des invariants (un montant n'est pas un entier, un ISBN n'est pas un prix).

Robin Milner résume l'idée par une formule : « well-typed programs don't go wrong ».
Un programme bien typé évite toute une famille d'erreurs, celles où une opération s'applique à une valeur qui ne la supporte pas.
Il peut rester faux sur le plan métier, d'où les tests.

### Les axes de classification

Les langages se situent sur plusieurs axes indépendants.

| Axe | Question | Exemples |
|-----|----------|----------|
| Statique ou dynamique | Les types sont-ils vérifiés avant l'exécution ou pendant ? | Statique : Java, C#, Rust, Haskell, Go. Dynamique : Python, JavaScript, Ruby |
| Fort ou faible | Le langage convertit-il les types sans demander ? | Faible : C, JavaScript (`"1" + 1`). Fort : Python (`"1" + 1` lève `TypeError`), Haskell |
| Nominal ou structurel | Deux types sont-ils compatibles par leur nom ou par leur forme ? | Nominal : Java, C#. Structurel : Go (interfaces), TypeScript, `Protocol` de Python |
| Explicite ou inféré | Faut-il écrire les types ? | Explicite : Java ancien, C. Inféré : Haskell, Rust, TypeScript, Kotlin |
| Graduel | Peut-on mélanger code typé et non typé ? | TypeScript, Python avec annotations, Typed Racket |

Python est dynamique et fort : il ne vérifie rien avant l'exécution, mais il refuse de convertir `Decimal` et `float` à votre place.
Les annotations et `pyright` en font un langage graduel : on ajoute un vérificateur statique par-dessus le langage, sans le changer.
Le vérificateur tourne en CI ; l'interpréteur ignore les annotations.

### Éléments de théorie des types

- **Lambda-calcul typé.** Alonzo Church (1940) ajoute des types au lambda-calcul pour écarter les termes absurdes.
  C'est l'origine des systèmes de types modernes.
- **Inférence de type.** L'algorithme de Hindley-Milner (années 1970-80, utilisé par ML puis Haskell) déduit les types sans annotation.
  Les langages récents en reprennent une version : `let x = 3` en Rust ou Kotlin, `auto` en C++.
- **Polymorphisme paramétrique.** Une fonction vaut pour tout type `T` : `list[T]`, `Optional[T]`. Ce sont les génériques de Java, C# et Python.
- **Types algébriques.** Les types somme (`A | B`) et produit (tuples, enregistrements) permettent de modéliser un domaine avec précision.
  `Decimal | None` oblige l'appelant à traiter l'absence.
- **Sous-typage et variance.** Si `B` est un sous-type de `A`, un `list[B]` n'est pas pour autant un `list[A]` si la liste est modifiable.
  Le principe de substitution de Liskov (le « L » de SOLID) en est la version objet.
- **Correspondance de Curry-Howard.** Un type est une proposition, un programme qui l'habite en est la preuve.
  Les assistants de preuve (Coq, Lean) s'appuient sur elle.
  C'est la version extrême de l'idée : le type garantit un énoncé.

Les systèmes de types vont de légers (Python graduel) à très expressifs (types dépendants d'Idris ou de Lean).
Plus le système est expressif, plus le compilateur démontre de propriétés, et plus il faut d'effort pour l'écrire.

### Dynamique, statique et tests

Un test vérifie un comportement sur des exemples choisis.
Un type vérifie une propriété sur tous les chemins du programme, y compris ceux qu'aucun test n'exerce.
Les deux se complètent : le type élimine les erreurs de forme, le test valide la règle métier.
Dans la boucle TDD, `pyright` ajoute un cran de rouge avant même que `pytest` ne tourne.

### Le cas `total` dans `calculator()`

L'historique de `master` contient le cas réel.
Le commit `fe738ec` ajoute la règle de taxe, sur une variable `total` qui valait `0`, donc un `int`, avec une signature `-> int` :

```python
def calculator(self) -> int:
    total = 0
    for _book in self._borrowed_books:
        total = total + 2 + (1 / total)
    return total
```

Python n'interdit rien. `1 / total` est une division vraie : elle renvoie un `float`.
Après la première affectation, `total` n'est plus un `int`, alors que la variable et la signature le prétendent.
Le type de la variable a changé en cours de route, et l'interpréteur n'a rien dit.

`pyright` infère le type de `total` à chaque affectation et le compare au contrat de la signature.
Il a signalé le retour (`reportReturnType` : un `float` n'est pas assignable à `int`).
Le commit `af4c085` fait taire ce diagnostic au lieu de le traiter :

```python
return total  # pyright: ignore[reportReturnType]
```

Le filet a fonctionné, puis il a été coupé.
Le vrai défaut était ailleurs, et aucun outil de types ne le montrait : au premier tour, `total` vaut `0` et `1 / total` lève `ZeroDivisionError`.
Le test écrit depuis la règle métier l'a révélé. Types et tests voient des erreurs différentes.

La correction de la journée traite la cause :

```python
def calculator(self) -> Decimal:
    total = Decimal("0")
    for book in self._borrowed_books:
        taxe = Decimal(0) if total == 0 else (1 / total).quantize(CENT, ROUND_HALF_UP)
        total = total + prix_du_livre(book.isbn()) + taxe
    return total
```

`total` reste un `Decimal` de bout en bout, la signature le dit, et le `ignore` a disparu.

Pour voir ce que `pyright` rattrape d'autre, le même piège se reproduit en initialisant `total = 0.0` avant d'ajouter des `Decimal` :
`Operator "+" not supported for types "float" and "Decimal"`, et en mode strict un type de retour `float | Unknown`.
À l'exécution, Python lèverait un `TypeError` au premier appel avec un livre.

Enseignements :

1. **Une variable change de type sans prévenir.** Le typage dynamique l'autorise ; l'inférence de `pyright` suit chaque affectation.
2. **Le type de retour déclaré est le contrat.** C'est pourquoi la règle `ANN` de ruff impose les annotations de signature.
3. **Réduire au silence est un choix de conception.** Un `# pyright: ignore` demande une justification écrite, sinon il masque un défaut.
4. **Le mode strict ferme les trous.** Les types `Unknown` sont signalés au lieu d'être acceptés.

Ces vérifications ne remplacent pas les tests de la section suivante.
Le test sur 22,48 € prouve que la taxe est bien calculée. Le type prouve que le calcul se fait en `Decimal` de bout en bout.

### Et avec un agent

Un agent produit du code plausible, et les erreurs de type font partie des fautes plausibles (un `float` à la place d'un `Decimal`, un `None` oublié).
Un vérificateur de types, comme un test, donne un verdict qui ne dépend pas de l'agent.
Le mode strict de `pyright` en CI joue ce rôle : l'agent peut proposer, la CI tranche.

## 4 - TDD et TAD

### Définitions

- **TDD** (Test-Driven Development) : on écrit un test qui échoue, puis le code minimal pour le faire passer, puis on nettoie.
  La boucle s'appelle rouge, vert, refactor.
- **TAD** (Test After Development) : on écrit le code, puis les tests.

### Comparaison

| | TDD | TAD |
|---|-----|-----|
| Ordre | Test, puis code | Code, puis test |
| Source de l'attendu | La règle métier | Le comportement du code existant |
| Signal rouge | Prouve que le test peut échouer | Absent : le test naît vert |
| Pression sur la conception | Le test force une API simple à appeler | Le code est déjà figé |
| Risque principal | Test trop lié à l'implémentation | Test qui recopie le code, bugs compris |

### Pourquoi l'ordre compte avec un agent

Un agent qui écrit le code puis les tests produit des tests calqués sur son propre code.
Les deux partagent la même erreur de compréhension, donc la vérification ne vérifie rien.
Le test écrit d'abord, à partir de la règle donnée par l'humain, ajoute un regard indépendant.

Un test qui passe dès sa première exécution ne prouve rien tout seul. Il faut vérifier qu'il peut échouer,
par exemple en cassant temporairement la règle dans le code.

### Quand le TAD reste utile

Sur du code existant sans tests (code hérité), on écrit d'abord des tests de caractérisation :
ils figent le comportement actuel pour pouvoir le modifier sans risque.
Ce TAD assumé sert de filet de sécurité. Pour un comportement nouveau, le TDD s'applique.

### Un faux départ, utile en cours

Au début de la journée, la question était : « Si tu devais ajouter un test à ce code, ferais-tu du TDD ? »
La première réponse de l'assistant disait oui, puis proposait de lire le code et d'écrire des tests qui décrivent son comportement actuel.
C'est du TAD présenté sous une étiquette TDD. L'humain a relevé que le TDD interdit de coder avant les tests.
La suite a corrigé le tir : le test a été écrit d'abord, à partir de la règle (2 EUR par livre).

## 5 - Les boucles bookai-python

### Point de départ

Le dépôt est le port Python d'un projet Java : `Book`, `LibraryMember`, `Library`.
Trois PR sont déjà fusionnées : le port (#1), `LibraryMember.calculator` (#2), un correctif de lint (#3).
L'environnement impose `ruff` (lint et format), `pyright` en mode strict et `pytest`. La CI rejoue ces commandes.

### Boucle 1 : calculator() et Decimal
Branche [`feat/calculator-decimal`](https://github.com/M1-ICE-2026-2027/bookai-python/tree/feat/calculator-decimal) · PR #15 · commit `311f4a0`

**Rouge.** Les tests partent de la règle « 2 EUR par livre ». Zéro livre passe.
Un livre échoue avec `ZeroDivisionError` : la formule divisait par un total encore nul (`1 / total`).
Le test, écrit depuis la règle, a révélé un défaut du code.

**Vert, puis décision métier.** Après le correctif de la division, le test à trois livres échoue (6,72 obtenu, 6 attendu).
Le code ajoutait une taxe égale à l'inverse du total, que le test ignorait.
Le test rouge a forcé une question de règle. Réponse de l'humain : la taxe est voulue.
Les attendus deviennent 2, 4,50 puis 4,50 + 2 + 1/4,50.

**Decimal.** Les montants passent à `Decimal`. La division 1 / 4,5 ne tombe pas juste, donc une règle d'arrondi s'impose.
Trois options : arrondir la taxe au centime à chaque livre, arrondir seulement le total, ne pas arrondir.
Choix de l'humain : au centime à chaque livre (`ROUND_HALF_UP`). Les tests deviennent exacts : 2, 4,50, 6,72.
Le test à quatre livres (8,87) passe dès sa première exécution. Il valide la règle, sans avoir été rouge.

**Refactor et standards.**
- Le bloc `if/else` de la taxe est réduit à une ligne (règle ruff `SIM108`).
- La règle `RET` est ajoutée au projet.
- Un espace parasite (`W293`) et un import inutilisé (`F401`) sont corrigés.

**Réutilisation.** `PRIX_PAR_LIVRE` monte au niveau du module. Une seconde méthode, `prix_avec_remise()`, applique une règle inventée pour l'exercice :
trois premiers livres à 2 EUR, les suivants à moitié prix. Quatre tests (0, 3, 4, 5 livres) échouent d'abord, faute de méthode.

**Un conflit utile.** Pendant la boucle, la constante est passée à 3 EUR dans l'éditeur. Sept tests sont devenus rouges.
L'agent s'est arrêté sans modifier ni commiter, et a demandé le prix voulu. Décision : 2 EUR.
Les tests ont joué le rôle de garde-fou entre deux auteurs.

### Boucle 2 : prix_du_livre branché sur calculator()
Branche [`feat/prix-du-livre`](https://github.com/M1-ICE-2026-2027/bookai-python/tree/feat/prix-du-livre) · PR #16 · commit `f17dcb0`

**Rouge.** Deux tests sur `prix_du_livre(isbn)` : un ISBN connu (`"111"` donne 12,50), un ISBN inconnu (`"999"` lève `LivreInconnuError`).
Le module n'existe pas : l'erreur arrive dès la collecte des tests.

**Vert.** Un module `catalogue.py` avec un dictionnaire en dur imite l'accès à une base de données.

**Branchement.** `calculator()` appelle `prix_du_livre(book.isbn())` à la place du prix fixe.
Les attendus sont recalculés à la main avec les prix du catalogue, avant de toucher au code :

| Livres | Calcul | Attendu |
|--------|--------|---------|
| 111 | 0 + 12,50 | 12,50 |
| 111, 222 | 12,50 + 9,90 + 1/12,50 (0,08) | 22,48 |
| 111, 222, 333 | 22,48 + 15,00 + 1/22,48 (0,04) | 37,52 |

Les trois tests échouent d'abord (le code rend 2, 4,50 et 6,72), puis passent. Un test couvre l'ISBN inconnu.

### Boucle 3 : la base devient SQLite
Branche [`feat/prix-sqlite`](https://github.com/M1-ICE-2026-2027/bookai-python/tree/feat/prix-sqlite) · PR #17 · commit `32ec60b`

**Rouge.** Un test ajoute un livre (`ajouter_livre("777", 4.20)`) et attend de le retrouver avec `prix_du_livre`.
Il prouve que le prix vient bien d'une base, car le dictionnaire en dur ne contient pas l'ISBN `777`.

**Vert.** `sqlite3` (bibliothèque standard), base en mémoire, table `livre(isbn, prix)`.
La requête est `SELECT prix FROM livre WHERE isbn = ?`, paramétrée pour éviter l'injection SQL.
Les prix sont stockés en texte pour garder la précision de `Decimal`.
La signature de `prix_du_livre` ne change pas, donc `calculator()` reste intact.

**Limites à discuter.** La base en mémoire repart de zéro à chaque lancement.
Les tests partagent la même connexion, d'où un ISBN dédié (`777`) pour éviter les collisions.

### Vue d'ensemble

| Boucle | Branche | PR | Base de la PR | Intention |
|--------|---------|----|---------------|-----------|
| 1 | `feat/calculator-decimal` | #15 | `master` | Montants en Decimal, taxe arrondie, remise par tranche |
| 2 | `feat/prix-du-livre` | #16 | `feat/calculator-decimal` | Prix lu dans un catalogue |
| 3 | `feat/prix-sqlite` | #17 | `feat/prix-du-livre` | Catalogue en SQLite |

## 6 - Livrer : worktrees, PR empilées, CI

- **Un worktree par branche.** `git worktree add` crée un second dossier de travail sur une autre branche.
  Les branches avancent en parallèle sans changer de dossier.
- **PR empilées.** La PR #16 part de la branche de #15, et #17 part de celle de #16.
  Chaque PR ne montre que son propre changement. Après la fusion de #15, GitHub peut recibler #16 sur `master`.
- **La CI vérifie.** Trois jobs : `lint` (ruff, pyright), `test` (pytest, Python 3.12 et 3.13) et `build` (lancé quand les deux premiers réussissent).
  Les contrôles locaux préparent la PR, la CI fait foi.
- **La fusion appartient à l'humain.** L'agent ouvre la PR et rapporte l'état des checks. Il ne fusionne pas.

## 7 - À retenir

1. Les principes 2, 3, 7, 9 et 10 du manifeste demandent une discipline technique : tests, intégration continue, conception simple.
2. XP fournit les pratiques. L'agentic coding leur donne un nouveau rôle : vérifier ce que l'agent produit.
3. Le TDD écrit l'attendu depuis la règle. Le TAD l'écrit depuis le code. Avec un agent, seul le TDD donne un regard indépendant.
4. Un test rouge est une question posée à l'humain : la règle est-elle celle du code ou celle du test ? (taxe, arrondi, prix)
5. Un test vert dès le premier lancement doit être vérifié : peut-il échouer ?
6. Les standards (ruff, pyright strict) sont des pratiques XP exécutables.
7. Un système de types vérifie la forme de tous les chemins, les tests vérifient la règle métier sur des exemples. Python dynamique gagne un filet statique avec les annotations et pyright.
8. Dans `master`, `total` partait en `int` et devenait `float` via `1 / total`. pyright l'a signalé, un `ignore` a coupé le signal, et le test a révélé la division par zéro. Un `ignore` masque un défaut.
9. Une PR par intention, empilées si elles dépendent les unes des autres.

## 8 - Exercices

1. **TAD contre TDD.** Sur la boucle 2, écrivez d'abord le code de `prix_du_livre`, puis les tests en lisant le code.
   Comparez avec les tests de la boucle. Quel test a changé ? Quelle erreur le TAD a-t-il laissée passer ?
2. **Casser le test.** Modifiez la règle d'arrondi (`ROUND_DOWN` au lieu de `ROUND_HALF_UP`). Quels tests échouent ? Lesquels restent verts, et pourquoi ?
3. **Règle métier.** Ajoutez une règle de remise fidélité (par exemple 10 % à partir de cinq livres). Écrivez les tests d'abord, avec les attendus calculés à la main.
4. **Persistance.** Remplacez `":memory:"` par un fichier. Quels tests deviennent fragiles ? Comment les isoler ?
5. **Types.** Sur `master`, retirez le `# pyright: ignore[reportReturnType]` de `calculator()` et lancez `pyright`. Quel diagnostic apparaît, et pourquoi ? Corrigez ensuite en changeant la signature, puis lancez `pytest` : quelle erreur reste visible seulement à l'exécution ?
6. **Classer.** Placez Python, Java, TypeScript, Go et Haskell sur les axes statique/dynamique, fort/faible, nominal/structurel.
7. **Manifeste.** Choisissez un principe parmi les douze. Trouvez dans les trois PR une trace concrète de ce principe.
