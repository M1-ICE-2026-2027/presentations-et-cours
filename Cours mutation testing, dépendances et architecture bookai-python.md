# Du test de mutation à l'architecture hexagonale : cours à partir de bookai-python

Ce cours prolonge le cours
[Agilité, XP, TDD et TAD](Cours%20agilité%20XP%20TDD%20TAD%20boucles%20bookai-python.md),
qui s'est arrêté sur la boucle 3 : `calculator()` lit ses prix dans une base de données SQLite.
Le dépôt est [bookai-python](https://github.com/M1-ICE-2026-2027/bookai-python).

Le fil du cours : mesurer la qualité des tests, chasser les smells du code de départ,
découvrir qu'un test ne se répète pas à cause d'un état global,
puis corriger la conception pas à pas jusqu'à l'architecture hexagonale,
et finir par les métriques et les tests d'architecture qui mesurent le résultat. La roue boucle sur le bloc 0.

## Plan

| # | Bloc |
|---|------|
| 0 | Ouverture et point de départ |
| 1 | Test de mutation |
| 2 | Refactoring et chasse aux smells |
| 3 | Typage |
| 4 | Typage fort et smells |
| 5 | Cohésion |
| | Pause |
| 6 | Dépendances |
| 7 | Injection de dépendances, Factory, Singleton |
| 8 | Abstractions et Repository |
| 9 | Découplage |
| | Pause |
| 10 | Testabilité : bouchons, espions, mocks, fakes, Testcontainers |
| 11 | Tests unitaires, sociaux et d'intégration |
| 12 | Architecture hexagonale et VSA |
| 13 | Métriques de qualité de code et tests d'architecture |

### Plan visuel

![Plan du cours en roue : 14 blocs, 5 actes, avec retour du bloc 13 au bloc 0](plan-du-cours.svg)

Chaque bloc contient de la théorie courte, un exemple tiré de bookai-python et un exercice.
Le code des blocs 2 à 12 vit dans quatre branches du dépôt (section « Code du cours »). Chaque bloc renvoie aux fichiers concernés.

## 0 - Ouverture et point de départ

### Où en est le dépôt

| Branche | PR | Contenu |
|---------|----|---------|
| `master` | | port Java vers Python, `calculator()` en `int` puis `float` |
| `feat/calculator-decimal` | #15 | montants en `Decimal`, taxe arrondie, remise par tranche |
| `feat/prix-du-livre` | #16 | `prix_du_livre(isbn)` branché sur `calculator()` |
| `feat/prix-sqlite` | #17 | catalogue dans une base de données SQLite |
| `feat/mutation-testing-tests-ia` | #18 | tests générés par une IA et test de mutation dans la CI |

Le code de départ du cours est celui de `feat/prix-sqlite`. Les démonstrations de l'annexe utilisent la PR #18.

### Code du cours

Le code des blocs 2 à 12 est dans quatre branches, chacune avec une PR en brouillon :

| Branche | PR | Blocs | Contenu |
|---------|----|-------|---------|
| `cours/blocs-2-3-exceptions-et-resultat` | [#22](https://github.com/M1-ICE-2026-2027/bookai-python/pull/22) | 2, 3 | exception qui porte sa donnée, `Trouve` ou `Inconnu`, `Resultat` et `ErreurPanier` du panier |
| `cours/bloc-4-typage-fort` | [#19](https://github.com/M1-ICE-2026-2027/bookai-python/pull/19) | 3, 4 | `Resultat`, `Isbn`, `Prix`, union de statuts, `match` exhaustif |
| `cours/blocs-5-11-refactoring-catalogue-tarification` | [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20) | 5 à 11 | extraction de `CalculateurDePrix`, port `Catalogue`, adaptateurs, racine de composition, conteneurs d'injection, doublures, test de contrat, mutation |
| `cours/bloc-8-repository-livres` | [#21](https://github.com/M1-ICE-2026-2027/bookai-python/pull/21) | 8, 10, 12 | Repository des livres, cas d'usage, tranche VSA |

Les trois premières partent de `feat/prix-sqlite`. La quatrième part de la troisième, qu'elle complète.
Les PR font tourner la CI (lint, `pyright` strict, tests sous Python 3.12 et 3.13) et ne seront pas fusionnées.
Le `README` de chaque branche donne la table fichier ↔ bloc. Lire le diff d'une branche : `git diff feat/prix-sqlite...<branche>`.

### Le code de départ

```python
# catalogue.py
_CONNEXION = sqlite3.connect(":memory:")
_CONNEXION.execute("CREATE TABLE livre (isbn TEXT PRIMARY KEY, prix TEXT NOT NULL)")
...
def prix_du_livre(isbn: str) -> Decimal:
    ligne = _CONNEXION.execute("SELECT prix FROM livre WHERE isbn = ?", (isbn,)).fetchone()
    ...
```

```python
# library_member.py
from bookai.catalogue import prix_du_livre

class LibraryMember:
    ...
    def calculator(self) -> Decimal:
        ...
            total = total + prix_du_livre(book.isbn()) + taxe
```

Gardez cet extrait en tête. Il contient trois défauts que le cours va faire apparaître un par un :
une connexion globale, un calcul de prix rangé dans une classe de membre, une dépendance directe sur une fonction concrète.

## 1 - Test de mutation

### Objectifs

- expliquer ce qu'un test de mutation mesure ;
- lire un rapport de mutants ;
- reconnaître un test qui fige un bogue ;
- repérer un mutant équivalent.

### Le principe

La couverture de lignes indique quelles lignes s'exécutent pendant les tests.
Elle ne dit rien sur les assertions. Un test sans `assert` couvre du code sans rien vérifier.

Le test de mutation fabrique des copies du code avec une petite modification chacune : `+` devient `-`, `2` devient `3`,
une constante devient `None`. Chaque copie est un **mutant**. L'outil lance les tests sur chaque mutant.

| Résultat | Signification |
|----------|---------------|
| Mutant **tué** | un test échoue : la modification est détectée |
| Mutant **survivant** | tous les tests passent : la modification passe inaperçue |
| **Sans test** | aucun test n'exécute la ligne modifiée |

Le score de mutation est la part de mutants tués. Les survivants sont la liste de travail.

### L'outil : mutmut

```bash
uv add --dev mutmut
uv run mutmut run          # génère les mutants et lance les tests
uv run mutmut results      # liste les survivants
uv run mutmut show <nom>   # affiche le diff d'un mutant
```

Configuration dans `pyproject.toml` :

```toml
[tool.mutmut]
source_paths = ["src/bookai/"]
pytest_add_cli_args_test_selection = ["tests/"]
```

mutmut fonctionne sous macOS et Linux. Sous Windows, passez par WSL.

### Démonstrations

Les démonstrations du bloc (tests générés par une IA, échec de mutmut sur `feat/prix-sqlite`) sont en [annexe](#annexe---démonstrations-du-bloc-1).

### Mutants équivalents

Certains survivants ne signalent aucun défaut de test. Exemple : `"INSERT INTO ..."` devient `"insert into ..."`.
Le SQL reste identique. On appelle cela un **mutant équivalent**. Aucun test ne peut le tuer.
Il faut les reconnaître et les ignorer, sans viser 100 %.

### Exercices

1. Lancez `mutmut run` sur `feat/mutation-testing-tests-ia`. Écrivez le test qui tue un des 4 survivants de `calculator`.
2. Sur `feat/prix-sqlite`, reproduisez l'échec de mutmut. Corrigez-le sans changer le code de production
   (indice : supprimez l'ISBN après le test). Quel inconvénient garde cette solution ?
3. Changez `ROUND_HALF_UP` en `ROUND_DOWN` dans `calculator()`. Quels tests échouent ? Que dit cela de la suite ?

## 2 - Refactoring et chasse aux smells

### Objectifs

- définir refactoring et smell ;
- chercher des smells dans le code de départ avec deux catalogues ;
- associer un refactoring à chaque smell trouvé ;
- trier les usages des exceptions.

Code, branche `cours/blocs-2-3-exceptions-et-resultat` (PR [#22](https://github.com/M1-ICE-2026-2027/bookai-python/pull/22)) : [`prix.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-2-3-exceptions-et-resultat/src/bookai/prix.py) (exception qui porte sa donnée, section « Le smell des exceptions »).

### Refactorer sous la protection des tests

Un refactoring change la structure du code et garde son comportement observable. Il avance par petits pas.
Chaque pas se termine par un lancement des tests.

Le filet de sécurité est la suite de tests, et le bloc 1 mesure sa solidité.
Avant de refactorer une zone, regardez ses mutants survivants. Un survivant signale un changement de comportement
que personne ne verrait. Écrivez d'abord le test qui le tue, puis refactorez.

Ressource : [Refactoring: What You Need To Know](https://youtu.be/K7xSsNpeM8I), Emily Bache (Guided Learning Hour).

### Deux catalogues

Un **smell** (« mauvaise odeur ») est un indice dans le code. Il désigne un endroit où regarder
et laisse le jugement au lecteur. Deux catalogues se lisent ensemble :

| Catalogue | Contenu | Question à laquelle il répond |
|-----------|---------|-------------------------------|
| [Code Smell](https://dev.to/mcsee/series/9470), Maxi Contieri | plus de 300 articles numérotés : le problème, la solution, un exemple | qu'est-ce qui sent mauvais ici ? |
| [Catalog of Refactorings](https://refactoring.com/catalog/), Martin Fowler | une fiche par refactoring, filtrable par étiquette | quel geste appliquer ? |

Le catalogue de Fowler se filtre par étiquette. L'étiquette
[variables](https://refactoring.com/catalog/?filter=tags-variables) regroupe les gestes sur les variables :
[Extract Variable](https://refactoring.com/catalog/extractVariable.html),
[Inline Variable](https://refactoring.com/catalog/inlineVariable.html),
[Rename Variable](https://refactoring.com/catalog/renameVariable.html),
[Split Variable](https://refactoring.com/catalog/splitVariable.html),
[Encapsulate Variable](https://refactoring.com/catalog/encapsulateVariable.html),
[Replace Derived Variable with Query](https://refactoring.com/catalog/replaceDerivedVariableWithQuery.html).

### Chasse dans le code de départ

Relisez `catalogue.py` et `library_member.py` (bloc 0). Voici ce qu'une première lecture donne :

| Smell | Dans bookai | Refactoring |
|-------|-------------|-------------|
| [Global Functions](https://dev.to/mcsee/code-smell-17-global-functions-4b82), [Singletons](https://dev.to/mcsee/code-smell-32-singletons-1ka) | `_CONNEXION` et `prix_du_livre` vivent au niveau du module. Tout appelant dépend de cet état. | injection par le constructeur (bloc 7) |
| [Comment Abusers](https://dev.to/mcsee/code-smell-05-comment-abusers-2ba5) | le commentaire sur la taxe explique un calcul qui n'a pas de nom | [Extract Function](https://refactoring.com/catalog/extractFunction.html) : `taxe_sur(total)` |
| nom qui ne dit pas le résultat | `calculator()` rend un total | [Change Function Declaration](https://refactoring.com/catalog/changeFunctionDeclaration.html) |
| état interne exposé | `borrowed_books()`, `books()` et `members()` rendent la liste interne. L'appelant la modifie sans passer par la classe : `member.borrowed_books().append(livre)` saute `book.borrow()`. | [Encapsulate Collection](https://refactoring.com/catalog/encapsulateCollection.html), puis types en lecture seule (bloc 4) |
| [Missed Preconditions](https://dev.to/mcsee/code-smell-15-missed-preconditions-7c3) | `ajouter_livre` accepte un prix négatif | type qui refuse la valeur (bloc 4) |
| [Exceptions Polluting](https://dev.to/mcsee/code-smell-26-exceptions-polluting-pbn) | `class LivreInconnuError(Exception): pass` : une classe vide, l'ISBN n'existe que dans le message | porter la donnée dans l'exception (section sur les exceptions) |

Cette liste n'est pas exhaustive. Les trois défauts annoncés au bloc 0 (connexion globale, calcul de prix rangé dans `LibraryMember`,
dépendance directe sur une fonction concrète) sont corrigés aux blocs 5 à 8.

### Les noms et les acronymes

Un nom doit se lire sans glossaire. L'article
[Le cauchemar des acronymes](https://bestofbusinessanalyst.fr/le-cauchemar-des-acronymes-le-petit-guide-de-survie-pour-une-communication-claire/)
(Alice Svadchii) décrit le mécanisme : un acronyme simplifie l'échange entre ceux qui partagent son sens
et exclut les autres. Ceux-ci hochent la tête sans avouer qu'ils ne savent pas. Deux règles pratiques :

1. Demandez ce que chaque lettre signifie, puis ce que l'acronyme désigne exactement. Les réponses divergent souvent.
2. N'inventez pas d'acronyme. Un terme du domaine partagé par tous (`Isbn`) convient.

Dans le code, les articles
[Abbreviations](https://dev.to/mcsee/code-smell-33-abbreviations-356o) et
[UPPERCASE Acronyms](https://dev.to/mcsee/code-smell-277-uppercase-acronyms-3adh)
de la série Code Smell traitent le même sujet.

Ce cours utilise TDD, TAD, SRP, DI, DIP, ISP et VSA. Pour chacun, écrivez en une phrase ce qu'il désigne,
sans regarder le cours. L'écart entre vos phrases illustre l'article.

### Le smell des exceptions

#### La signature ment

```python
def prix_du_livre(isbn: str) -> Decimal: ...
```

Cette signature promet un `Decimal`. Elle peut aussi lever `LivreInconnuError`, ce qu'aucun outil ne signale à l'appelant.
Python n'a pas d'exceptions vérifiées. La page
[Avoid Exceptions](https://xtrem-tdd.netlify.app/flavours/design/avoid-exceptions/) (Xtrem TDD) prend l'exemple
d'une division et dit que `double -> double -> double` ment sur son contrat, puisque le dénominateur nul n'y figure pas.
Elle appelle un flux basé sur les exceptions un « goto caché » et vise un code dont les signatures disent tout.

#### Quatre situations à distinguer

| Situation | Exemple dans bookai | Outil |
|-----------|---------------------|-------|
| Cas attendu par le métier | une personne saisit un ISBN inconnu dans une recherche | valeur de retour typée (bloc 3) |
| Valeur que le métier interdit | un prix négatif | type qui refuse la valeur (bloc 4) |
| Invariant cassé, panne technique | un livre emprunté absent du catalogue, disque plein | exception, remontée jusqu'à la frontière |
| Erreur attrapée puis ignorée | `except Exception: return Decimal(0)` | smell : agir (journaliser, relancer) ou ne pas attraper |

Les articles de la série Code Smell qui correspondent :
[Exceptions for Expected Cases](https://dev.to/mcsee/code-smell-73-exceptions-for-expected-cases-504c) (n° 73,
« do not use exceptions for flow control »),
[Exceptions Polluting](https://dev.to/mcsee/code-smell-26-exceptions-polluting-pbn) (n° 26, n'écrire une classe d'exception que si elle
se comporte différemment),
[Return Codes](https://dev.to/mcsee/code-smell-72-return-codes-19p7) (n° 72, le pôle opposé),
[Nested Try/Catch](https://dev.to/mcsee/code-smell-80-nested-try-catch-3o5c) (n° 80),
[Exception Try Too Broad](https://dev.to/mcsee/code-smell-132-exception-try-too-broad-3f8n) (n° 132),
[Unthrown Exceptions](https://dev.to/mcsee/code-smell-288-unthrown-exceptions-2c92) (n° 288),
[Incomplete Error Information](https://dev.to/mcsee/code-smell-244-incomplete-error-information-2bem) (n° 244).

#### Première correction : une exception qui porte sa donnée

```python
class LivreInconnuError(LookupError):
    """Un livre emprunté est absent du catalogue : les données sont incohérentes."""

    def __init__(self, isbn: str) -> None:
        super().__init__(f"livre inconnu : {isbn}")
        self.isbn = isbn
```

Le constructeur garde sa signature : le reste du cours ne change pas. Un test lit `info.value.isbn`
au lieu de chercher du texte dans le message. `LookupError` place l'erreur dans la famille de `KeyError` et `IndexError`.

#### Ce que l'on évite : l'erreur avalée

```python
def _prix(self, isbn: str) -> Decimal:
    try:
        return self._catalogue.prix_du_livre(isbn)
    except Exception:
        return Decimal(0)
```

Avec un livre inconnu et un livre à 12,50, `total()` rend 12,50. Le livre inconnu est devenu gratuit, sans trace.
La vidéo [Stop swallowing exceptions](https://youtu.be/YlkY1PBGO3Y) (Amigoscode) traite ce cas.

#### Nuances

- En Python, les exceptions font partie des idiomes du langage (`KeyError`, `StopIteration`, la philosophie « demander pardon plutôt que
  permission »). La règle réserve l'exception à l'exceptionnel et écrit le reste dans la signature.
- Une exception brute ne doit pas sortir du système. La page Xtrem TDD la juge désagréable pour l'utilisateur et informative pour un attaquant.
  L'adaptateur d'entrée (bloc 12) la traduit en réponse claire : « livre inconnu » pour un cas attendu, message générique et journal pour une panne.
- Les blocs 7 à 11 gardent `prix_du_livre` avec son exception : le seul appelant est `calculator()`, pour des livres déjà empruntés.
  Si une recherche par saisie arrive, le résultat typé du bloc 3 s'impose.

Le bloc 3 montre comment le typage écrit les cas attendus dans la signature. Le bloc 4 étend l'idée à d'autres smells.

### Exercices

1. Choisissez deux lignes du tableau de chasse. Appliquez le refactoring sur `feat/prix-sqlite`, un petit pas à la fois, tests lancés après chaque pas.
2. Cherchez les `except` dans bookai et dans deux dépôts de l'[exercice de revue de code](exercice-revue-de-code-architectures.md).
   Classez chacun dans le tableau des quatre situations.
3. Écrivez la variante « erreur avalée » ci-dessus, puis lancez `mutmut run` sur la branche des tests de l'IA.
   Quels mutants survivent dans `_prix` ?

### Ressources du bloc

- Série [Code Smell](https://dev.to/mcsee/series/9470), Maxi Contieri.
- [Catalog of Refactorings](https://refactoring.com/catalog/?filter=tags-variables), Martin Fowler.
- [Avoid Exceptions](https://xtrem-tdd.netlify.app/flavours/design/avoid-exceptions/), Xtrem TDD (Les Tontons Crafters).
- [Why exceptions should be exceptional](https://medium.com/@mohsen_rajabi/why-exceptions-should-be-exceptional-97360856e286), Mohsen Rajabi.
- [Dysfunctional Programming in Java (5): No Exceptions](https://medium.com/@johnmcclean/dysfunctional-programming-in-java-5-no-exceptions-5f37ac594323), John McClean.
- [Stop swallowing exceptions](https://youtu.be/YlkY1PBGO3Y), Amigoscode (vidéo).
- [Refactoring: What You Need To Know](https://youtu.be/K7xSsNpeM8I), Emily Bache (vidéo).
- [Code Maintainability: How to Make Changes Safer](https://kodus.io/en/enhancing-code-maintainability-guide/), Edvaldo Freitas (Kodus).
  Le guide recommande d'améliorer la maintenabilité dans les PR ordinaires et de croiser plusieurs signaux (complexité, duplication, couplage, smells, fréquence de changement).
- [Le cauchemar des acronymes](https://bestofbusinessanalyst.fr/le-cauchemar-des-acronymes-le-petit-guide-de-survie-pour-une-communication-claire/), Alice Svadchii.
- [Code maintainability: what is it and why is it important](https://blog.jetbrains.com/qodana/2026/05/code-maintainability-what-is-it-and-why-is-it-important/), blog JetBrains Qodana (mai 2026).
- [Recherche partagée Google AI Mode](https://share.google/aimode/FqEwupTpl3h0TwL2Z), citée en séance.

## 3 - Typage

Le cours précédent a présenté les systèmes de types et le cas `total` dans `calculator()`. Ce bloc utilise le typage
comme outil de conception, puis comme remède au smell des exceptions vu au bloc 2.
Les extraits utilisent la syntaxe des génériques de Python 3.12 (`class Ok[T]`, `type Resultat[T, E] = ...`), celle de bookai.

### Objectifs

- nommer ce qu'un type exprime ;
- utiliser `NewType` pour distinguer des valeurs de même représentation ;
- utiliser `Protocol` pour décrire un besoin ;
- distinguer exception et erreur métier ;
- écrire une erreur métier dans le type de retour : `Maybe`, union nommée, `Either` ;
- enchaîner les étapes avec `map`, `and_then`, `filter` et `reduce`.

Code : [`resultat.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-4-typage-fort/src/bookai/resultat.py) (`Ok`, `Err`, `map`, `and_then`, `filter`), branche `cours/bloc-4-typage-fort` (PR [#19](https://github.com/M1-ICE-2026-2027/bookai-python/pull/19)).

Code des démonstrations, branche `cours/blocs-2-3-exceptions-et-resultat` (PR [#22](https://github.com/M1-ICE-2026-2027/bookai-python/pull/22)) : [`prix.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-2-3-exceptions-et-resultat/src/bookai/prix.py) (`Trouve` ou `Inconnu`), [`avant.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-2-3-exceptions-et-resultat/src/bookai/avant.py) (exceptions), [`panier.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-2-3-exceptions-et-resultat/src/bookai/panier.py) (`lire_isbn`, `ErreurPanier`, `total_du_panier`), [`resultat.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-2-3-exceptions-et-resultat/src/bookai/resultat.py).

### Les annotations comme contrat

`pyright` en mode strict vérifie les signatures. Une signature est une promesse :

```python
def prix_du_livre(isbn: str) -> Decimal: ...
```

Cette ligne dit : donnez-moi une chaîne, je rends un `Decimal`. Elle ne dit pas ce qui se passe pour un ISBN inconnu
(l'exception `LivreInconnuError`). Python n'a pas d'exceptions vérifiées : aucun outil n'oblige l'appelant à y penser.
Les sections de ce bloc montrent comment le type peut le dire.

### Éviter la confusion de valeurs

`member_id`, `name`, `email` et `isbn` sont tous des `str`. Rien n'empêche d'appeler `prix_du_livre(member.email())`.
`NewType` crée un type distinct, sans coût à l'exécution :

```python
from typing import NewType

Isbn = NewType("Isbn", str)

def prix_du_livre(isbn: Isbn) -> Decimal: ...

prix_du_livre(Isbn("111"))   # accepté
prix_du_livre("111")         # refusé par pyright
```

Compromis : plus de précision, plus de cérémonie. Un type par concept qui compte, pas un par champ.

### Structurel et nominal

Python typé a deux manières de dire « cet objet convient » :

| Style | Mécanisme | Exemple |
|-------|-----------|---------|
| Nominal | l'objet hérite d'une classe | `class CatalogueSqlite(Catalogue)` |
| Structurel | l'objet a les bonnes méthodes | `Protocol` |

Un `Protocol` décrit un comportement attendu. Toute classe qui a les méthodes convient, sans hériter de rien.
C'est l'outil des blocs 8 et 9.

Référence : [Protocols dans la spécification du typage Python](https://typing.python.org/en/latest/spec/protocol.html) (définition, sous-typage structurel, `@runtime_checkable`, membres de protocole).

### Exception et erreur métier

Beaucoup de langages emploient le même mécanisme (`raise`) pour deux situations différentes.

| | Exception | Erreur métier |
|---|-----------|---------------|
| Nature | une situation que le code ne sait pas traiter à cet endroit | une issue prévue par le domaine |
| Fréquence | rare | courante |
| Exemples dans bookai | base de données inaccessible, livre emprunté absent du catalogue | ISBN saisi inconnu, prix trop élevé |
| Qui la traite | la frontière de l'application | l'appelant direct, dans le flux normal |
| Où elle s'écrit | `raise` | dans le type de retour |

Un critère de tri : l'appelant peut-il agir sur cette issue dans le déroulement normal du traitement ?
Si oui, c'est une erreur métier. Elle fait partie de ce que la fonction peut répondre, donc du type qu'elle rend.
Écrite dans le type, l'erreur devient une intention lisible, au lieu d'un `raise` caché dans le corps de la fonction.

### Trois formes pour écrire l'échec dans le type

| Forme | Python | Intention lue dans la signature |
|-------|--------|---------------------------------|
| Maybe | `Decimal \| None` | « il y a un prix, ou rien » |
| Union nommée | `Trouve \| Inconnu` | une variante par issue, avec les mots du domaine |
| Either (Result) | `Ok[T] \| Err[E]` | « un résultat de type `T`, ou une erreur de type `E` » |

#### D'où viennent Maybe et Either

Ces deux types viennent des langages fonctionnels typés. Ils écrivent l'absence et l'échec comme des valeurs ordinaires.

- **Maybe** (ou *Option*) : une valeur, ou rien. Deux variantes : `Some(valeur)` et `Nothing`.
- **Either** : l'une de deux valeurs, de types différents. Haskell les nomme `Left` et `Right`. Par convention, `Left` porte l'erreur
  et `Right` la valeur correcte (*right* veut aussi dire « juste »). Quand le côté gauche est toujours une erreur, d'autres langages
  parlent de **Result**, avec `Ok` et `Err`.

| Langage | Absence | Succès ou erreur |
|---------|---------|------------------|
| Haskell | `Maybe` (`Just`, `Nothing`) | `Either` (`Left`, `Right`) |
| OCaml, F# | `option` (`Some`, `None`) | `result` (`Ok`, `Error`) |
| Scala | `Option` (`Some`, `None`) | `Either` (`Left`, `Right`) |
| Rust | `Option` (`Some`, `None`) | `Result` (`Ok`, `Err`) |
| Java | `Optional` | aucun type standard |
| Python | `X \| None` | aucun type standard |
| ce cours | `X \| None` | `Resultat` (`Ok`, `Err`), noms empruntés à Rust |

#### Maybe : l'absence

```python
def prix_ou_rien(isbn: str) -> Decimal | None: ...

prix_ou_rien("111").quantize(CENT)    # pyright : "quantize" is not a known attribute of "None"
```

`pyright` oblige à traiter le cas `None` avant d'utiliser la valeur. `None` dit qu'il manque quelque chose
et ne dit pas pourquoi : ISBN inconnu, catalogue vide, livre retiré ?

Un `Maybe` complet (`Some` ou `Nothing`, voir ci-dessus) ajoute les opérations `map` et `and_then` décrites plus bas pour `Either`.
`X | None` est la forme native de Python.

#### Union nommée : une variante par issue

Deux petites classes décrivent les deux issues, avec les mots du domaine :

```python
@dataclass(frozen=True)
class Trouve:
    prix: Decimal


@dataclass(frozen=True)
class Inconnu:
    isbn: str


ResultatPrix = Trouve | Inconnu
```

Le catalogue expose `chercher_prix(isbn) -> ResultatPrix`. Le calculateur traite chaque issue avec `match` :

```python
def _prix(self, isbn: str) -> Decimal:
    match self._catalogue.chercher_prix(isbn):
        case Trouve(prix):
            return prix
        case Inconnu(inconnu):
            raise LivreInconnuError(inconnu)
```

`pyright` en mode strict vérifie l'exhaustivité. Ajoutez une troisième issue (`Epuise`) à `ResultatPrix` :
l'erreur `reportMatchNotExhaustive` apparaît à chaque `match` qui l'oublie. Le compilateur désigne tous les endroits à revoir.

Ce code fait un choix métier : pour un livre déjà emprunté, un ISBN absent du catalogue signale des données incohérentes.
`_prix` transforme alors le résultat en exception. La recherche faite par une personne, elle, garde le résultat :
un ISBN inconnu y est un cas normal.

#### Either : l'échec avec sa raison

`Trouve` joue le rôle d'un `Ok[Decimal]` et `Inconnu` celui d'un `Err[LivreInconnu]`.
Le type `Either` (aussi appelé `Result`) généralise cette forme : la même paire de classes sert pour toutes les erreurs,
et elle apporte des opérations pour enchaîner les étapes.

```python
@dataclass(frozen=True)
class Ok[T]:
    valeur: T

    def map[U](self, f: Callable[[T], U]) -> "Ok[U]":
        return Ok(f(self.valeur))

    def and_then[U, F](self, f: Callable[[T], "Resultat[U, F]"]) -> "Resultat[U, F]":
        return f(self.valeur)

    def filter[F](self, condition: Callable[[T], bool], erreur: F) -> "Ok[T] | Err[F]":
        return self if condition(self.valeur) else Err(erreur)


@dataclass(frozen=True)
class Err[E]:
    erreur: E

    def map(self, f: Callable[[Never], object]) -> "Err[E]":
        return self

    def and_then(self, f: Callable[[Never], object]) -> "Err[E]":
        return self

    def filter(self, condition: Callable[[Never], bool], erreur: object) -> "Err[E]":
        return self


type Resultat[T, E] = Ok[T] | Err[E]
```

- `Ok` porte la valeur, `Err` porte l'erreur. `Resultat[T, E]` est l'union des deux.
- `map`, `and_then` et `filter` agissent sur `Ok` et laissent `Err` intact : la première erreur traverse les étapes suivantes.
- Dans `Err`, la fonction reçue a pour paramètre `Never`, le type qui n'a aucune valeur. Cela dit que `Err` n'appelle jamais cette fonction.
  C'est aussi ce qui permet à `pyright` de typer les `lambda` écrites dans une chaîne.

#### Où les trouver : code maison ou bibliothèque

Python n'a ni `Maybe` ni `Either` dans sa bibliothèque standard, seulement `X | None`. Deux voies : écrire les types soi-même, ou importer une bibliothèque.

| Voie | Import | À retenir |
|------|--------|-----------|
| Écrire soi-même | aucun : la trentaine de lignes ci-dessus | on voit ce que le type contient, on choisit ses noms, on n'ajoute aucune dépendance |
| [result](https://github.com/rustedpy/result) | `from result import Ok, Err, Result` | un `Result` à la Rust, avec `map` et `and_then`. Les noms sont ceux du cours. |
| [returns](https://github.com/dry-python/returns) (dry-python) | `from returns.result import Success, Failure, Result` et `from returns.maybe import Some, Nothing, Maybe` | `Maybe` et `Result`, avec `map` et `bind`, plus des outils de composition |
| [Expression](https://github.com/dbrattli/Expression) | `from expression import Ok, Error, Some, Nothing` | `Option` et `Result` inspirés de F#, avec `map`, `bind` et `filter` |

Installation : `uv add returns`. Les noms changent d'une bibliothèque à l'autre : `and_then` du cours s'appelle `bind` dans `returns` et dans `Expression`.
La chaîne du cours devient avec `returns` :

```python
lire_isbn(saisie).bind(catalogue.chercher_prix).map(arrondi_au_centime)   # lire_isbn rend Success(...) ou Failure(...)
```

Avant d'adopter une bibliothèque, regardez la date de sa dernière version sur PyPI et les versions de Python qu'elle prend en charge.
Le cours écrit ses propres types pour montrer leur contenu. Sur un projet, une bibliothèque entretenue évite de les maintenir soi-même.

### Une signature honnête

Les types du domaine et la version à `Either` du catalogue (le `Catalogue` du bloc 8 garde la version à exception ; le `LivreRepository` du même bloc rend des `Resultat`) :

```python
Isbn = NewType("Isbn", str)


@dataclass(frozen=True)
class IsbnInvalide:
    saisie: str


@dataclass(frozen=True)
class LivreInconnu:
    isbn: Isbn


@dataclass(frozen=True)
class PrixTropEleve:
    maximum: Decimal


type ErreurPanier = IsbnInvalide | LivreInconnu | PrixTropEleve


class Catalogue(Protocol):
    def chercher_prix(self, isbn: Isbn) -> Resultat[Decimal, LivreInconnu]: ...
```

| Version | Signature de `prix_de_la_saisie` | Ce que l'appelant lit |
|---------|----------------------------------|-----------------------|
| Exception | `(catalogue, saisie: str) -> Decimal` | un prix |
| Either | `(catalogue, saisie: str) -> Resultat[Decimal, ErreurPanier]` | un prix, ou l'une des trois erreurs nommées |

Le type liste les erreurs possibles, et `pyright` le vérifie. Une fonction qui déclare `Resultat[Decimal, IsbnInvalide]`
et enchaîne `chercher_prix` est refusée : `Err[LivreInconnu]` n'est pas assignable. Un `match` qui oublie une erreur est refusé aussi :
`Unhandled type: "Err[LivreInconnu]"`. Ajouter une quatrième erreur à `ErreurPanier` fait apparaître tous les endroits à revoir.

### Enchaîner sans `if` ni `try`

Une saisie d'ISBN traverse quatre étapes : lire l'ISBN, chercher le prix, arrondir au centime, refuser un prix supérieur à 100.
Version à exceptions, avec le `Catalogue` du bloc 8 (il lève `LivreInconnuError`) et deux nouvelles exceptions,
`IsbnInvalideError` et `PrixTropEleveError` :

```python
def prix_de_la_saisie(catalogue: Catalogue, saisie: str) -> Decimal:
    texte = saisie.strip()
    if not texte.isdigit():
        raise IsbnInvalideError(saisie)
    prix = catalogue.prix_du_livre(Isbn(texte))  # peut lever LivreInconnuError
    prix = prix.quantize(CENT, ROUND_HALF_UP)
    if prix > PRIX_MAX:
        raise PrixTropEleveError(prix)
    return prix
```

Trois exceptions sont possibles, la signature n'en annonce aucune. Version à `Either`, étape par étape :

```python
def lire_isbn(saisie: str) -> Resultat[Isbn, IsbnInvalide]:
    texte = saisie.strip()
    if texte.isdigit():
        return Ok(Isbn(texte))
    return Err(IsbnInvalide(saisie))


def arrondi_au_centime(prix: Decimal) -> Decimal:
    return prix.quantize(CENT, ROUND_HALF_UP)
```

```python
def prix_de_la_saisie(catalogue: Catalogue, saisie: str) -> Resultat[Decimal, ErreurPanier]:
    return (
        lire_isbn(saisie)
        .and_then(catalogue.chercher_prix)
        .map(arrondi_au_centime)
        .filter(lambda prix: prix <= PRIX_MAX, PrixTropEleve(PRIX_MAX))
    )
```

La chaîne se lit de haut en bas, sans `if` ni `try`. À chaque étape, une erreur déjà présente traverse la suite sans la déclencher.

| Opération | Rôle | Autres noms |
|-----------|------|-------------|
| `map` | transformer la valeur, si elle existe | `fmap`, `select` |
| `and_then` | enchaîner une étape qui peut elle-même échouer | `flatMap`, `bind`, `andThen` |
| `filter` | changer la valeur en erreur si une condition échoue | `filter` de `Optional` (Java), `Option` (Scala, Rust) |
| `reduce` | combiner une liste de résultats en un seul | `fold` |

Un conteneur qui offre `map` et `and_then` s'appelle une **monade**. Le mot aide à chercher de la documentation,
et il n'est pas nécessaire pour s'en servir.

`reduce` traite un panier entier. Le total s'arrête à la première erreur : les saisies suivantes ne sont pas consultées dans le catalogue.

```python
def total_du_panier(
    catalogue: Catalogue, saisies: Sequence[str]
) -> Resultat[Decimal, ErreurPanier]:
    def ajouter(
        total: Resultat[Decimal, ErreurPanier], saisie: str
    ) -> Resultat[Decimal, ErreurPanier]:
        return total.and_then(
            lambda somme: prix_de_la_saisie(catalogue, saisie).map(lambda prix: somme + prix)
        )

    return reduce(ajouter, saisies, Ok(Decimal(0)))
```

### À la frontière

Une seule fonction décide ce qui arrive à l'utilisateur. L'adaptateur d'entrée (bloc 12) lit le résultat avec `match`
et traduit chaque erreur en réponse. Un second `match` sur `ErreurPanier` garde la vérification d'exhaustivité de `pyright` :

```python
def code_erreur(erreur: ErreurPanier) -> int:
    match erreur:
        case IsbnInvalide(_):
            return 400
        case LivreInconnu(_):
            return 404
        case PrixTropEleve(_):
            return 422


def code_http(resultat: Resultat[Decimal, ErreurPanier]) -> int:
    match resultat:
        case Ok(_):
            return 200
        case Err(erreur):
            return code_erreur(erreur)
```

Les exceptions restent à leur place : une panne technique remonte jusqu'à la frontière, où un gestionnaire unique la journalise
et répond par un message générique.

### Choisir la forme

1. Une absence sans cause intéressante : `X | None`.
2. Quelques issues avec des noms du domaine : union nommée et `match`.
3. Plusieurs étapes à enchaîner, des erreurs variées : `Either` avec `and_then`.
4. Une valeur que le métier interdit : un type qui la refuse à la construction. La page
   [Avoid Exceptions](https://xtrem-tdd.netlify.app/flavours/design/avoid-exceptions/) (Xtrem TDD) crée un `NonZeroDouble`
   pour que la division par zéro ne puisse plus s'écrire. Pour bookai : un `Prix` positif (exercice 2, corrigé au bloc 4).
   La même page propose aussi de passer des rappels (`onSuccess`, `onError`), à manier avec prudence.

Le coût : un vocabulaire à partager dans l'équipe, des `lambda` plus nombreuses. Les bibliothèques possibles sont citées dans « Où les trouver ».

Les extraits de ce bloc ont été exécutés : `ruff`, `pyright` en mode strict et `pytest` (12 tests) passent.

### Exercices

1. Introduisez `Isbn` dans `Book.isbn()` et dans `prix_du_livre`. Lancez `pyright`. Combien d'appels cassent-ils ?
   Corrigez-les. Les tests existants passent-ils sans modification ?
2. Écrivez un type `Prix` qui rend un prix négatif impossible à représenter. Que renvoie sa fabrique pour une valeur invalide :
   une exception ou un résultat ? Argumentez. Le bloc 4 en donne une version.
3. Ajoutez l'erreur `LivreIndisponible` à `ErreurPanier`. Quels `match` `pyright` signale-t-il ?
4. Réécrivez `total_du_panier` avec une boucle `for` au lieu de `reduce`. Comparez la lecture et le comportement à la première erreur.

## 4 - Typage fort et smells

Le bloc 2 a dressé la liste des smells et le bloc 3 a traité celui des exceptions. Ce bloc élargit : plusieurs familles de smells
disparaissent quand le type en dit plus. La vérification passe du lecteur et des tests à `pyright`.

« Typage fort » désigne ici des types précis, vérifiés par `pyright` en mode strict. Python refuse déjà `"1" + 1` à l'exécution,
mais il ignore les annotations. Sans `pyright` dans la CI, un type reste un commentaire.

Les blocs 5 à 11 gardent les `str` et les `Decimal` d'origine, pour que chaque extrait reste lisible.
L'exercice final peut introduire les types de ce bloc.

### Objectifs

- relier des smells du catalogue à une technique de typage ;
- remplacer une primitive par un type du domaine (`NewType`, objet-valeur) ;
- écrire des états qui s'excluent sous forme d'union ;
- garder la vérification d'exhaustivité d'un `match` ;
- reconnaître les smells que le typage ne règle pas.

Code, branche `cours/bloc-4-typage-fort` (PR [#19](https://github.com/M1-ICE-2026-2027/bookai-python/pull/19)) : [`valeurs.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-4-typage-fort/src/bookai/valeurs.py), [`book.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-4-typage-fort/src/bookai/book.py), [`library_member.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-4-typage-fort/src/bookai/library_member.py), [`erreurs_panier.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-4-typage-fort/src/bookai/erreurs_panier.py).

### Le principe : réduire l'ensemble des valeurs possibles

Un type désigne un ensemble de valeurs. `str` en contient une infinité : des ISBN, des emails, des noms, du texte quelconque.
Le métier en accepte beaucoup moins. Les smells de ce bloc viennent de cet écart.
L'article [Primitive Obsession](https://dev.to/mcsee/code-smell-122-primitive-obsession-4a55) (n° 122) le résume :
un email est un sous-ensemble des chaînes, un âge valide un sous-ensemble des réels, un port un sous-ensemble des entiers.

Deux formules guident le bloc :

- « Make illegal states unrepresentable » (Yaron Minsky) : écrire les types de sorte qu'un état interdit ne puisse pas s'écrire.
- [Parse, don't validate](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/) (Alexis King) :
  transformer une donnée brute en type précis une seule fois, à l'entrée, puis faire circuler ce type.

### Carte : smell, type, refactoring

| Smell | Dans bookai | Ce que le type exprime | Refactoring |
|-------|-------------|------------------------|-------------|
| [Primitive Obsession](https://dev.to/mcsee/code-smell-122-primitive-obsession-4a55) (122), [String Validations](https://dev.to/mcsee/code-smell-121-string-validations-38ph) (121), [Missed Preconditions](https://dev.to/mcsee/code-smell-15-missed-preconditions-7c3) (15) | `Book("Dune", "111", 1965, "Herbert")` et `ajouter_livre("444", Decimal("-5"))` passent `pyright` | un type par concept : `NewType`, objet-valeur | [Replace Primitive with Object](https://refactoring.com/catalog/replacePrimitiveWithObject.html) |
| [Boolean Variables](https://dev.to/mcsee/code-smell-07-boolean-variables-3koj) (7), [State as Properties](https://dev.to/mcsee/code-smell-35-state-as-properties-4kbn) (35) | `_is_available` et `_borrowed_books` disent la même chose deux fois | une union d'états | [Replace Type Code with Subclasses](https://refactoring.com/catalog/replaceTypeCodeWithSubclasses.html) |
| [Exceptions for Expected Cases](https://dev.to/mcsee/code-smell-73-exceptions-for-expected-cases-504c) (73), [Null](https://dev.to/mcsee/code-smell-12-null-la4) (12), [Return Codes](https://dev.to/mcsee/code-smell-72-return-codes-19p7) (72) | `prix_du_livre` lève une exception | `Maybe`, union nommée, `Either` (bloc 3) | [Introduce Special Case](https://refactoring.com/catalog/introduceSpecialCase.html) pour le `None` |
| [Mutable Getters](https://dev.to/mcsee/code-smell-256-mutable-getters-1e4e) (256), [Setters](https://dev.to/mcsee/code-smell-28-setters-2hih) (28) | `borrowed_books()` rend la liste interne | `Sequence`, `tuple`, `frozen=True` | [Encapsulate Collection](https://refactoring.com/catalog/encapsulateCollection.html) |
| [Switch/case/elseif](https://dev.to/mcsee/code-smell-36-switch-case-elseif-else-if-statements-h6c) (36), [Switches With Defaults](https://dev.to/mcsee/code-smell-110-switches-with-defaults-1ibb) (110), [Instance Type Checking](https://dev.to/mcsee/code-smell-23-instance-type-checking-1i90) (23) | la traduction d'une erreur en code HTTP | union fermée et `match` exhaustif | [Replace Conditional with Polymorphism](https://refactoring.com/catalog/replaceConditionalWithPolymorphism.html), variante par les données |

### Primitive Obsession : un type par concept qui compte

Le code de départ accepte ces appels, et `pyright` strict ne dit rien :

```python
livre = Book("Dune", "111", 1965, "Herbert")   # titre, auteur et ISBN sont tous des str
ajouter_livre("444", Decimal("-5"))            # un prix négatif
ajouter_livre(alice.email(), Decimal(1))       # un email pris pour un ISBN
```

Le premier appel range « Herbert » dans l'ISBN. Le deuxième écrit un prix négatif dans le catalogue : `prix_du_livre("444")` rend `-5`.

#### Premier cran : `NewType`

Le bloc 3 a introduit `Isbn`. On ajoute `MemberId` pour l'identifiant du membre :

```python
Isbn = NewType("Isbn", str)
MemberId = NewType("MemberId", str)
```

Avec `Book.__init__(..., isbn: Isbn)`, la première ligne est refusée :

```text
error: Argument of type "Literal['Herbert']" cannot be assigned to parameter "isbn" of type "Isbn"
```

`pyright` refuse aussi `prix_du_livre(alice.member_id())` : `MemberId` et `Isbn` sont deux types distincts.
`NewType` distingue des valeurs de même représentation. Le contenu reste libre : `Isbn("abc")` passe.
Le titre et l'auteur restent des `str`, et les intervertir passe toujours. Réservez les types aux concepts qui portent une règle ou un vocabulaire.

#### Second cran : l'objet-valeur qui refuse sa valeur

Un prix négatif est un état interdit. Un objet-valeur le rend impossible à construire :

```python
@dataclass(frozen=True)
class Prix:
    """Un montant en euros, fini et positif ou nul."""

    montant: Decimal

    def __post_init__(self) -> None:
        if not self.montant.is_finite() or self.montant < 0:
            raise ValueError(f"prix invalide : {self.montant}")

    def plus(self, autre: "Prix") -> "Prix":
        return Prix(self.montant + autre.montant)
```

`ajouter_livre(isbn: Isbn, prix: Prix)` ne reçoit plus que des prix valides :

```text
error: Argument of type "Decimal" cannot be assigned to parameter "prix" of type "Prix"
```

Le constructeur est la seule porte. Après lui, aucune fonction n'a à revérifier. Le test « un prix négatif est refusé » s'écrit
une fois, sur `Prix`, au lieu d'une fois par fonction qui reçoit un prix. `pyright` ne lit pas les valeurs :
`Prix(Decimal("-5"))` passe `pyright` et lève `ValueError` à l'exécution.

Deux portes d'entrée, selon la nature de l'échec (tableau du bloc 3) :

```python
@dataclass(frozen=True)
class PrixInvalide:
    saisie: str


def lire_prix(saisie: str) -> Resultat[Prix, PrixInvalide]:
    try:
        return Ok(Prix(Decimal(saisie)))
    except (InvalidOperation, ValueError):
        return Err(PrixInvalide(saisie))
```

- Le code construit `Prix(Decimal("-5"))` : c'est un bogue du programme, le constructeur lève.
- Une personne saisit `-5` : c'est un cas attendu, `lire_prix` rend `Err(PrixInvalide("-5"))`.

Le `try` reste à la frontière, où une bibliothèque lève. Il convertit l'exception en erreur typée, et la suite du traitement ne voit que le type.

#### Le test de mutation et la valeur limite

Dans `Prix`, le mutant `< 0` devenu `<= 0` survit tant qu'aucun test ne construit un prix nul. Le test `Prix(Decimal(0))` le tue :
un survivant désigne un test manquant (bloc 1).

### États qui s'excluent : une union plutôt qu'un booléen

`Book._is_available` et `LibraryMember._borrowed_books` portent la même information à deux endroits.
Rien ne les garde d'accord :

```python
alice.borrow_book(livre)
bob.borrow_book(livre)              # le même livre, emprunté deux fois : aucune erreur
bob.borrowed_books().append(livre)  # saute book.borrow() : is_available() reste True
```

Après les deux premières lignes, `livre.is_available()` vaut `False`, et le livre figure dans la liste d'Alice et dans celle de Bob.
Les articles [Boolean Variables](https://dev.to/mcsee/code-smell-07-boolean-variables-3koj) (n° 7) et
[State as Properties](https://dev.to/mcsee/code-smell-35-state-as-properties-4kbn) (n° 35) décrivent ce défaut.

Pour savoir qui détient le livre, on ajoute une donnée à l'un des états. Une union de petites classes l'écrit :

```python
@dataclass(frozen=True)
class Disponible:
    pass


@dataclass(frozen=True)
class Emprunte:
    par: MemberId


type Statut = Disponible | Emprunte


@dataclass(frozen=True)
class DejaEmprunte:
    isbn: Isbn
    par: MemberId
```

```python
class Book:
    def __init__(self, title: str, author: str, year: int, isbn: Isbn) -> None:
        ...
        self._statut: Statut = Disponible()

    def emprunter(self, par: MemberId) -> Resultat[Emprunte, DejaEmprunte]:
        match self._statut:
            case Emprunte(detenteur):
                return Err(DejaEmprunte(self._isbn, detenteur))
            case Disponible():
                emprunt = Emprunte(par)
                self._statut = emprunt
                return Ok(emprunt)
```

```python
class LibraryMember:
    def borrow_book(self, book: Book) -> Resultat[Emprunte, DejaEmprunte]:
        resultat = book.emprunter(self._member_id)
        if isinstance(resultat, Ok):
            self._borrowed_books.append(book)
        return resultat
```

Le livre ne peut plus être « disponible et détenu par Bob » : cet état n'a pas de représentation. Le double emprunt rend `Err(DejaEmprunte(...))`.
L'exhaustivité du `match` joue comme au bloc 3 : un troisième état (`Reserve`) désigne tous les `match` à compléter.

Ce pas change le comportement : le double emprunt, accepté en silence jusque-là, devient une erreur. Un refactoring pur garde le comportement (bloc 2).
Ici, écrivez d'abord le test qui échoue (« le second membre ne peut pas emprunter le même livre »), puis changez le code.

Deux repères pour choisir la forme :

| États | Forme |
|-------|-------|
| sans donnée, fixes (`DISPONIBLE`, `EMPRUNTE`) | `Enum` |
| avec des données propres à chaque état (`Emprunte.par`) | union de classes immuables |

Le résultat de `borrow_book` peut être ignoré par l'appelant, et `pyright` strict ne le dit pas. La règle `reportUnusedCallResult`
(désactivée par défaut) le signale : `Result of call expression is of type "Resultat[Emprunte, DejaEmprunte]" and is not used`.
La règle est large : elle signale tout résultat ignoré, un `Cursor` renvoyé par `execute` comme un `Decimal` dans un `pytest.raises`.
Activée sur tout bookai, elle produit 21 erreurs, dont 14 concernent un `Resultat`. Activez-la fichier par fichier,
avec `# pyright: reportUnusedCallResult=true` en tête des modules qui manipulent des erreurs typées (voir `library_member.py` de la branche).

### Les cas d'échec deviennent des types

Les exceptions pour des cas attendus, le `None` qui cache un échec et les codes de retour disent la même chose hors du type : « cet appel peut échouer ».
Le bloc 3 a montré trois formes qui l'écrivent dans la signature. Elles servent d'autres smells de la carte :

| Smell | Forme du bloc 3 |
|-------|-----------------|
| un `None` rendu pour deux raisons différentes ([Null](https://dev.to/mcsee/code-smell-12-null-la4)) | union nommée : une variante par raison |
| une exception pour un cas attendu | `Either` : `Resultat[T, E]` |
| un code de retour à tester à la main ([Return Codes](https://dev.to/mcsee/code-smell-72-return-codes-19p7)) | `Either`, avec `and_then` pour enchaîner |

Le catalogue de Fowler connaît deux gestes sur ce sujet :
[Replace Error Code with Exception](https://refactoring.com/catalog/replaceErrorCodeWithException.html) et
[Replace Exception with Precheck](https://refactoring.com/catalog/replaceExceptionWithPrecheck.html).
Le type de retour est une troisième voie, que `pyright` vérifie.

### Collections et mutabilité : la lecture seule dans le type

`borrowed_books()` rend la liste interne. Le tableau de chasse du bloc 2 a relevé le défaut.
Le type de retour dit déjà quelque chose :

```python
def borrowed_books(self) -> Sequence[Book]:
    return tuple(self._borrowed_books)
```

```text
error: Cannot access attribute "append" for class "Sequence[Book]"
```

Deux protections s'additionnent. `Sequence` retire `append` du type, ce que `pyright` vérifie. Le `tuple` fournit une copie,
la solution de [Mutable Getters](https://dev.to/mcsee/code-smell-256-mutable-getters-1e4e) (n° 256), qui protège aussi à l'exécution.
Un `Sequence` qui masquerait la vraie liste laisserait passer un `cast` ou un appel venu d'un code non typé.

Une comparaison `member.borrowed_books() == [livre]` échoue contre un tuple : écrivez `== (livre,)`.

Les mêmes outils protègent les valeurs :

| Besoin | Outil | Ce que `pyright` dit |
|--------|-------|----------------------|
| objet-valeur qui ne change plus | `@dataclass(frozen=True)` | `Attribute "montant" is read-only` |
| constante | `PRIX_MAX: Final = Decimal(100)` | `"PRIX_MAX" is declared as Final and cannot be reassigned` |
| séquence en lecture seule | `Sequence[T]`, `tuple[T, ...]` | l'attribut `append` n'existe pas |

### Valider à la frontière : « parse, don't validate »

Une fonction qui vérifie et ne retient rien perd l'information :

```python
def verifier_isbn(saisie: str) -> None:       # lève si la saisie est invalide
    ...

catalogue.prix_du_livre(saisie)               # la fonction suivante reçoit toujours un str
```

Chaque fonction en aval revérifie ou fait confiance, et le type ne dit pas laquelle. L'article
[String Validations](https://dev.to/mcsee/code-smell-121-string-validations-38ph) (n° 121) pose la question : si vous validez une chaîne,
quel objet du domaine manque ?

La version qui transforme rend la preuve sous forme de type :

```python
def lire_isbn(saisie: str) -> Resultat[Isbn, IsbnInvalide]: ...   # bloc 3

def chercher_prix(self, isbn: Isbn) -> Resultat[Decimal, LivreInconnu]: ...
```

`chercher_prix` n'accepte plus un `str` brut. La frontière est l'endroit où une donnée brute entre : saisie, ligne SQLite, JSON, message.
Au-delà, seuls circulent des types du domaine.

Une réserve : `NewType` n'empêche pas `Isbn("abc")`. Une convention (seul `lire_isbn` construit un `Isbn`) tient la règle.
Un objet-valeur avec contrôle dans `__post_init__` (comme `Prix`) l'impose.

### `match` exhaustif : ne pas le désarmer

Un `match` sur une union fermée remplace une chaîne de `if` sur des codes. `pyright` vérifie qu'aucune variante n'est oubliée,
tant que le `match` ne contient pas de cas par défaut :

```python
def code_avec_defaut(erreur: ErreurPanier) -> int:
    match erreur:
        case IsbnInvalide():
            return 400
        case LivreInconnu():
            return 404
        case _:
            return 500
```

Ajoutez une quatrième erreur (`LivreIndisponible`) à `ErreurPanier` : `pyright` ne dit rien. `PrixTropEleve` et la nouvelle erreur tombent
dans le `case _` et reçoivent 500. L'article [Switches With Defaults](https://dev.to/mcsee/code-smell-110-switches-with-defaults-1ibb)
(n° 110) décrit ce piège.

`assert_never` garde la vérification et un cas par défaut à l'exécution :

```python
def code_garde(erreur: ErreurPanier) -> int:
    match erreur:
        case IsbnInvalide():
            return 400
        case LivreInconnu():
            return 404
        case PrixTropEleve():
            return 422
        case _:
            assert_never(erreur)
```

```text
error: Argument of type "LivreIndisponible" cannot be assigned to parameter "arg" of type "Never"
```

L'union fermée et le `match` rangent le comportement par opération : ajouter une opération est simple, et ajouter une variante désigne
les `match` à compléter. Le polymorphisme le range par variante : ajouter une variante est simple, ajouter une opération touche toutes les classes.
Choisissez selon ce qui change le plus souvent.

### Autres pistes

Ces cas ne sont pas développés dans le cours. Chaque ligne se teste sur bookai ou sur un dépôt de l'exercice de revue de code.

| Smell | Piste de typage |
|-------|-----------------|
| [Boolean APIs](https://dev.to/mcsee/code-smell-270-boolean-apis-3ddn) (270), [Flag Variables](https://dev.to/mcsee/code-smell-62-flag-variables-1a9p) (62) : un paramètre `bool` qui change le sens de l'appel | un `Enum` ou deux fonctions ([Remove Flag Argument](https://refactoring.com/catalog/removeFlagArgument.html)) |
| [Too Many Arguments](https://dev.to/mcsee/code-smell-10-too-many-arguments-4o67) (10), paramètres qui voyagent ensemble | une classe immuable en paramètre, avec `kw_only=True` ([Introduce Parameter Object](https://refactoring.com/catalog/introduceParameterObject.html)) |
| une ligne SQL lue par position (`ligne[0]` dans `prix_du_livre`, où `fetchone()` rend `Any`) | un `NamedTuple` ou une dataclass dans l'adaptateur ([Encapsulate Record](https://refactoring.com/catalog/encapsulateRecord.html)) |
| [Constants and Magic Numbers](https://dev.to/mcsee/code-smell-02-constants-and-magic-numbers-obb) (2), [Constants as Numbers](https://dev.to/mcsee/code-smell-249-constants-as-numbers-568) (249) | `Enum`, `Literal`, `Final` ([Replace Magic Literal](https://refactoring.com/catalog/replaceMagicLiteral.html)) |
| un ordre d'appels à respecter (valider avant de payer) | un type par étape : `valider(panier) -> PanierValide`, `payer(panier: PanierValide)` |
| des grandeurs de même représentation (euros et jours, montants de devises différentes) | `NewType` ou objet-valeur par grandeur |
| une chaîne d'`isinstance` ([Instance Type Checking](https://dev.to/mcsee/code-smell-23-instance-type-checking-1i90), n° 23) | union fermée et `match`, ou polymorphisme |

### Ce que le typage ne règle pas

- Les smells de structure : [God Objects](https://dev.to/mcsee/code-smell-14-god-objects-5185), méthode trop longue, code dupliqué, envie de fonctionnalité.
  Leurs remèdes sont des refactorings de structure (blocs 5 et suivants).
- Le code non annoté. `Any` (le `fetchone()` de SQLite), `cast` et `# type: ignore` coupent la chaîne de vérification.
- Les valeurs. `pyright` vérifie des types ; le constructeur et les tests vérifient les valeurs. La suite de tests et le test de mutation restent nécessaires :
  un type écrit une fois ce que dix tests répétaient, et il laisse le calcul de la taxe à vérifier.
- Le coût. Chaque type ajoute un nom, une conversion, une ligne de plus dans les tests. Créez un type quand une règle s'applique à la valeur
  (prix positif, ISBN valide), quand deux valeurs de même représentation se confondent (ISBN et email), ou quand la valeur traverse plusieurs couches.

### Exercices

1. Ajoutez `Isbn`, `MemberId` et `Prix` à `feat/prix-sqlite`. Combien d'appels `pyright` signale-t-il ? Lesquels l'exécution ne verrait pas ?
2. Écrivez `Prix` et ses tests. Quel mutant survit sans le test du prix nul ? Vérifiez avec `mutmut`.
3. Écrivez le test du double emprunt, constatez son échec, puis remplacez `_is_available` par l'union `Disponible | Emprunte`.
   Quels appelants `pyright` désigne-t-il ?
4. Ajoutez `LivreIndisponible` à `ErreurPanier`. Comparez `code_avec_defaut` et `code_garde` : lequel `pyright` signale-t-il ?
5. Choisissez trois smells de la carte. Cherchez-les dans deux dépôts de l'[exercice de revue de code](exercice-revue-de-code-architectures.md).
   Pour chacun, dites si un type le corrige ou si la correction relève de la structure.

### Ressources du bloc

- Série [Code Smell](https://dev.to/mcsee/series/9470), Maxi Contieri : les articles 2, 7, 10, 12, 15, 23, 28, 35, 36, 62, 72, 73, 110, 121, 122, 249, 256 et 270 sont liés dans le texte.
- [Catalog of Refactorings](https://refactoring.com/catalog/), Martin Fowler.
- [Parse, don't validate](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/), Alexis King.
- [Avoid Exceptions](https://xtrem-tdd.netlify.app/flavours/design/avoid-exceptions/), Xtrem TDD : le `NonZeroDouble`, un type qui refuse la valeur.

## 5 - Cohésion

### Objectifs

- définir la cohésion d'une classe ;
- la mesurer à la main ;
- extraire une responsabilité.

Code, branche `cours/blocs-5-11-refactoring-catalogue-tarification` (PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) : [`tarif.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/tarif.py), [`library_member.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/library_member.py) (après extraction).

### Définition

Une classe est cohésive quand ses méthodes travaillent sur les mêmes données et servent la même raison de changer.
Le principe de responsabilité unique (SRP) formule la même idée : une classe a une seule raison de changer.

Lecture : [God Objects](https://dev.to/mcsee/code-smell-14-god-objects-5185), n° 14 de la série Code Smell.

### Un test simple : qui utilise quelle donnée ?

Prenez `LibraryMember` sur `feat/prix-sqlite`. Le test se fait en deux tableaux : ce que chaque méthode lit dans la classe,
puis ce qu'elle tire de l'extérieur.

**Les attributs de la classe**

| Méthode | `_member_id` | `_name` | `_email` | `_borrowed_books` |
|---------|:------------:|:-------:|:--------:|:-----------------:|
| `__init__()` | x | x | x | x |
| `member_id()` | x | | | |
| `name()` | | x | | |
| `email()` | | | x | |
| `borrowed_books()` | | | | x |
| `borrow_book()` | | | | x |
| `return_book()` | | | | x |
| `calculator()` | | | | x |
| `prix_avec_remise()` | | | | x |

**Ce que la classe tire de l'extérieur**

| Méthode | Collaborateurs appelés | Définitions de module utilisées |
|---------|------------------------|---------------------------------|
| `borrow_book()` | `Book.borrow()` | |
| `return_book()` | `Book.return_book()` | |
| `calculator()` | `Book.isbn()`, `prix_du_livre()` (qui lit la connexion SQLite globale `_CONNEXION`) | `CENT`, `Decimal`, `ROUND_HALF_UP` |
| `prix_avec_remise()` | | `NB_LIVRES_SANS_REMISE`, `PRIX_PAR_LIVRE`, `FACTEUR_LIVRE_APRES_REMISE`, `CENT`, `Decimal`, `ROUND_HALF_UP` |

Les autres méthodes (`__init__`, `member_id()`, `name()`, `email()`, `borrowed_books()`) n'appellent rien d'extérieur.

### Lire les deux tableaux

Le premier tableau seul suggère une classe presque cohésive : cinq des huit méthodes (hors constructeur) lisent `_borrowed_books`.
Le second tableau corrige cette impression.

Parmi les attributs, `calculator()` et `prix_avec_remise()` lisent la liste d'emprunts seule, et `prix_avec_remise()` n'en utilise que la taille.
Aucune des deux ne lit l'identité ni les coordonnées du membre. Elles dépendent en revanche de beaucoup d'éléments extérieurs :
`calculator()` du catalogue (donc de la connexion SQLite globale), de l'arrondi et de la taxe ; `prix_avec_remise()` de trois constantes de remise.
Ce sont des règles de tarification.

Une évolution de la tarification oblige à modifier la classe qui décrit un membre. Deux raisons de changer vivent dans une classe :
la vie du membre (identité, emprunts) et la tarification.

Le second tableau fait apparaître deux autres défauts :

- `calculator()` lit les prix du catalogue, `prix_avec_remise()` utilise la constante `PRIX_PAR_LIVRE`.
  Deux règles de prix cohabitent sans lien entre elles.
- `borrow_book()` et `return_book()` appellent `Book` pour changer son état, en plus de modifier la liste.
  La liste et le livre portent la même information (voir le bloc 4).

### Extraire la tarification

Une classe `CalculateurDePrix` reçoit une liste de livres et rend un montant :

```python
class CalculateurDePrix:
    def __init__(self, catalogue: Catalogue) -> None:
        self._catalogue = catalogue

    def total(self, livres: Sequence[Book]) -> Decimal:
        total = Decimal("0")
        for livre in livres:
            # au prix se rajoute une taxe égale à l'inverse du total, arrondie au centime
            taxe = Decimal(0) if total == 0 else (1 / total).quantize(CENT, ROUND_HALF_UP)
            total = total + self._catalogue.prix_du_livre(livre.isbn()) + taxe
        return total
```

`LibraryMember` perd `calculator()` et `prix_avec_remise()`. Il garde l'identité et les emprunts.
`prix_avec_remise()` devient la fonction `total_avec_remise(livres)` du même module `tarif.py`.
Le paramètre `catalogue` du constructeur prépare le bloc 7.

### Exercice

Faites les deux tableaux pour `Library`. La classe est-elle cohésive ? Que feriez-vous de `books()` et `members()` ?

## 6 - Dépendances

### Objectifs

- distinguer couplage entrant et sortant ;
- repérer une dépendance cachée ;
- lire un graphe d'imports ;
- relier une dépendance de comportement au style de test qu'elle permet.

### Qu'est-ce qu'une dépendance

Un module A dépend de B quand A ne compile ou ne se comporte plus correctement si B change.
Le couplage mesure la force de cette dépendance. Un couplage fort rend la modification coûteuse et le test difficile.

### Le graphe de départ

```mermaid
flowchart LR
    LM[library_member.py] -->|import| CAT[catalogue.py]
    CAT -->|crée à l'import| DB[(SQLite en mémoire)]
```

`library_member.py` importe une fonction concrète de `catalogue.py`. `catalogue.py` crée la base de données SQLite **au moment de l'import**.
Importer le module suffit à déclencher un effet de bord.

Dans bookai, ce qui conserve les prix est une base de données SQLite. Le cours emploie **infrastructure de persistance**
pour désigner, en général, tout ce qui conserve des données au-delà de l'exécution du programme :
un SGBD relationnel (SQLite, PostgreSQL), une base NoSQL, un fichier, un service distant.
Il écrit « base de données » quand il parle de SQLite ou de PostgreSQL.

### Quatre sortes de dépendances

| Sorte | Exemple dans bookai | Problème |
|-------|---------------------|----------|
| Visible | `from bookai.catalogue import prix_du_livre` | on la voit en haut du fichier |
| Cachée | la connexion `_CONNEXION` partagée | rien dans la signature ne l'annonce |
| Au chargement | création de la base de données à l'import | l'ordre des imports compte |
| De comportement | `calculator()` compte sur ce que fait `prix_du_livre` : une requête SQL qui rend un prix ou lève `LivreInconnuError` | le test de `calculator()` exécute cette opération |

Les trois premières décrivent par où A atteint B. La quatrième décrit ce que A attend de B : la valeur rendue, l'effet produit, l'erreur levée.
Toute collaboration en crée une, que la dépendance soit visible ou cachée. La dépendance cachée fait échouer mutmut sur `feat/prix-sqlite` (voir l'annexe).

### La dépendance de comportement vue par les tests

Martin Fowler décrit deux manières d'écrire un test unitaire dans [UnitTest](https://martinfowler.com/bliki/UnitTest.html),
avec les termes de Jay Fields :

| Style | Collaborateurs | Ce qui arrive si le collaborateur a un défaut |
|-------|----------------|-----------------------------------------------|
| Solitaire | remplacés par des doublures | les tests de la classe restent verts |
| Social | les vrais objets | les tests de la classe peuvent échouer aussi |

Un test social accepte la dépendance de comportement : il porte sur la classe et tient les collaborateurs pour corrects.
Fowler rapporte que les praticiens de XP ne trouvaient pas difficile de repérer le vrai défaut, même quand des tests voisins échouaient.
Ils mettaient une doublure quand la collaboration était gênante (*awkward*), par exemple un service distant de vérification de carte bancaire.
Certains y ajoutent la base de données et le système de fichiers, à cause du non-déterminisme et de la lenteur.
Fowler présente cela comme une consigne utile. Une ressource stable et assez rapide peut rester dans un test unitaire, ajoute-t-il.

Appliqué à `calculator()` :

| Collaborateur | Nature | Test solitaire | Test social |
|---------------|--------|:--------------:|:-----------:|
| `Book` | objet en mémoire, déterministe | possible | possible, sans coût |
| `prix_du_livre` | accès à la base de données, câblé au niveau du module | impossible : rien à substituer | impossible sans la vraie base de données |

La base de données de bookai (SQLite en mémoire) est rapide. Le blocage vient de l'état partagé et de la dépendance câblée :

- le test ne choisit pas ses données : les ISBN `111`, `222` et `333` sont créés à l'import ;
- ce qu'un test ajoute par `ajouter_livre` reste pour les suivants, d'où l'ISBN `777` réservé et l'échec de mutmut ;
- une panne SQL fait échouer le test de la tarification, qui vérifie en réalité les deux ensemble.

Le test de `calculator()` est donc un test d'intégration. Aucun test unitaire de la tarification ne peut s'écrire tant que la dépendance reste câblée.
L'injection (bloc 7) rend le choix au test : doublure, fake en mémoire ou vrai SQLite. Les blocs 10 et 11 classent les tests qui en résultent.

### Exercice

Dessinez le graphe d'imports du paquet `bookai` avec `python -c "import bookai"` ou à la main.
Quel module est le plus dépendu (couplage entrant) ? Lequel dépend du plus grand nombre de modules (couplage sortant) ?

Pour chaque collaborateur de `calculator()`, dites si un test solitaire et un test social sont possibles aujourd'hui. Justifiez.

## 7 - Injection de dépendances, Factory, Singleton

### Objectifs

- injecter une dépendance par le constructeur ;
- placer la construction à un seul endroit ;
- expliquer pourquoi le Singleton est un anti-patron ;
- distinguer le Singleton du cycle de vie géré par un conteneur ;
- nommer les trois durées de vie d'un objet : singleton, scoped, transient ;
- situer la bibliothèque d'injection : elle se configure dans la racine de composition, nulle part ailleurs.

Code, branche `cours/blocs-5-11-refactoring-catalogue-tarification` (PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) : [`composition.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/composition.py), [`catalogue_sqlite.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/catalogue_sqlite.py), dossier [`conteneurs/`](https://github.com/M1-ICE-2026-2027/bookai-python/tree/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/conteneurs) (`dependency-injector`, `punq`, `wireup`), [`test_conteneurs.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/tests/test_conteneurs.py).

### Injection de dépendances

Une classe reçoit ses collaborateurs au lieu de les créer ou de les chercher.

Avant :

```python
from bookai.catalogue import prix_du_livre     # la classe choisit son catalogue

total = total + prix_du_livre(book.isbn())
```

Après :

```python
class CalculateurDePrix:
    def __init__(self, catalogue: Catalogue) -> None:   # on lui donne son catalogue
        self._catalogue = catalogue
```

`Catalogue` désigne ici le rôle attendu. Le bloc 8 le définit avec un `Protocol`.

Les formes d'injection :

| Forme | Usage |
|-------|-------|
| Par constructeur | dépendance obligatoire, forme par défaut |
| Par paramètre de méthode | dépendance propre à un seul appel |
| Par attribut (setter) | à éviter : l'objet existe dans un état incomplet |

Python n'a pas besoin d'un conteneur d'injection pour démarrer : un assemblage à la main suffit.
Passé quelques classes, une bibliothèque prend le relais (voir « Racine de composition »).

### Le Singleton, vu dans bookai

Le Singleton garantit une seule instance, accessible globalement. En Python, un module est chargé une fois :
une variable de module est un Singleton sans le dire. `_CONNEXION` en est un.

```python
_CONNEXION = sqlite3.connect(":memory:")       # Singleton déguisé
```

### Pourquoi c'est un anti-patron

| Problème | Preuve dans bookai |
|----------|--------------------|
| État partagé entre les tests | l'ISBN `777` ne s'insère qu'une fois : la deuxième exécution échoue |
| Dépendance cachée | la signature de `prix_du_livre` ne mentionne pas la connexion |
| Ordre d'exécution | un test peut dépendre de l'ajout fait par un autre |
| Parallélisme | une connexion SQLite partagée entre threads pose problème |
| Substitution impossible | on ne peut pas donner un autre catalogue à `calculator()` |

Lecture : [Singletons](https://dev.to/mcsee/code-smell-32-singletons-1ka) (n° 32) et
[Global Functions](https://dev.to/mcsee/code-smell-17-global-functions-4b82) (n° 17), série Code Smell.

### Ce qui reste légitime

Une instance unique est parfois utile : un journal (logger), une configuration, un pool de connexions.
Ces objets ne portent pas d'état propre à une requête et supportent l'accès concurrent.
La connexion elle-même fait exception : elle porte une transaction et se partage mal entre threads. Elle est **scoped** (une par requête, comme un `DbContext` en C#), jamais singleton.
La bonne manière est de **créer l'objet une fois, à la racine de l'application, et de le passer** à ceux qui en ont besoin.
Le conteneur d'injection de Spring appelle cela le scope `singleton` : l'instance est unique,
et chaque classe la reçoit en paramètre. Les conteneurs Python offrent la même durée de vie (voir « Racine de composition »).
Le tableau du [cours détaillé](Cours%20détaillé%20ICE%20Patrons%20architectures%20et%20test.md) le reprend (chapitre 3).

### Factory

Une fabrique construit un objet complexe et cache les détails de sa construction.
Ici, `creer_catalogue` est le seul endroit qui connaît SQLite :

```python
def creer_catalogue(chemin: str = ":memory:") -> CatalogueSqlite:
    return CatalogueSqlite(sqlite3.connect(chemin))
```

Un conteneur d'injection reprend ce rôle : un fournisseur `Factory` ou `Singleton` est une fabrique déclarée (voir « Racine de composition »).

### Racine de composition

Un seul endroit assemble les objets de l'application. On l'appelle la **racine de composition**
(*composition root*, expression de Mark Seemann : [article](https://blog.ploeh.dk/2011/07/28/CompositionRoot/)).
Dans la plupart des applications, la racine de composition est le point d'entrée lui-même : le `main`, le script de démarrage,
ou la phase de démarrage du framework (création de l'application FastAPI, `lifespan`, fabrique d'application). Il supervise tout le *bootup* : lecture de la configuration, création des adaptateurs, câblage, lancement.
Une classe ou un module dédié (`composition.py` dans bookai) sert à garder le point d'entrée court, et le point d'entrée l'appelle.
C'est le seul endroit qui sait que le `Catalogue` est un `CatalogueSqlite`. Les autres modules ne l'importent pas.

#### L'assemblage à la main

```python
def creer_calculateur(chemin: str = ":memory:") -> CalculateurDePrix:
    catalogue = creer_catalogue(chemin)
    for isbn, prix in (("111", "12.50"), ("222", "9.90"), ("333", "15.00")):
        catalogue.ajouter_livre(isbn, Decimal(prix))
    return CalculateurDePrix(catalogue)
```

Règle de lecture : le mot `sqlite3` n'apparaît que dans la fabrique et dans l'adaptateur.
Le calcul de prix ne le connaît plus.

```mermaid
flowchart LR
    COMP[composition.py<br/>à la main ou conteneur] -->|crée| CALC[CalculateurDePrix]
    COMP -->|crée| CATS[CatalogueSqlite]
    COMP -->|injecte| CALC
    CALC -->|utilise| CATP{{Catalogue}}
    CATS -.->|convient à| CATP
```

Pour trois objets, ce code suffit. Il montre ce qu'un conteneur automatise : construire chaque objet dans le bon ordre
et lui donner ses collaborateurs. Une application réelle compte des dizaines de classes, des durées de vie différentes,
des variantes de test et de production. Passé quelques classes, on n'écrit plus cet assemblage à la main.
La racine de composition est l'endroit où l'on fait intervenir une **bibliothèque d'injection de dépendances**, appelée *conteneur*
(sans rapport avec un conteneur Docker, voir ci-dessous).

#### Qu'est-ce qu'un conteneur d'injection

Un **conteneur d'injection de dépendances** (*DI container*, *conteneur IoC*) est une bibliothèque qui crée, configure et injecte
les dépendances dont les objets ont besoin. Il sert à :

- éviter l'instanciation manuelle : au lieu d'appeler des constructeurs partout, on déclare au conteneur les services et leurs dépendances ;
- réduire le couplage : les classes demandent ce dont elles ont besoin, le plus souvent par leur constructeur, sans savoir comment on le fabrique ;
- faciliter les tests : une vraie dépendance se remplace par une doublure (bouchon, fake) sans toucher à la classe testée ;
- gérer la durée de vie des objets : singleton, scoped ou transient (section « Les durées de vie »).

Le mot « conteneur » prête à confusion avec Docker. Les deux sont sans rapport :

| | Conteneur d'injection | Conteneur Docker |
|-|-----------------------|------------------|
| Nature | un objet de votre programme, fourni par une bibliothèque | un processus isolé du système, lancé à partir d'une image |
| Rôle | construire les objets et leur donner leurs dépendances | empaqueter et isoler un programme avec son environnement |
| Où il vit | dans la mémoire du programme, pendant son exécution | sur la machine hôte, autour du programme |
| Dans ce cours | bloc 7 | bloc 10 (Testcontainers) |

Le cours écrit « conteneur d'injection » (ou « conteneur IoC ») pour le premier et « conteneur Docker » pour le second.

Le nom du conteneur change selon l'écosystème :

| Écosystème | On déclare avec | Le conteneur construit s'appelle |
|------------|-----------------|----------------------------------|
| C# / .NET | `IServiceCollection` (`AddSingleton`, `AddScoped`, `AddTransient`) | `IServiceProvider`, obtenu par `BuildServiceProvider()` |
| Java / Spring | `@Configuration`, `@Bean` | `ApplicationContext` |
| Java / Guice | `Module` | `Injector` |
| Python | selon la bibliothèque : `register`, `Provider`, `Module`, `DeclarativeContainer` | `Container` ou `Injector` |

**Service Locator** nomme un usage du conteneur : une classe lui demande ses collaborateurs (`GetService<Catalogue>()` en C#,
`conteneur.resolve(Catalogue)` en Python) au lieu de les recevoir. En C#, injecter `IServiceProvider` dans une classe métier produit ce résultat.
La règle 3 des règles d'usage l'écarte.

#### Ce que fait un conteneur

| Fonction | Dans bookai |
|----------|-------------|
| Associer une abstraction à une implémentation | `Catalogue` → `CatalogueSqlite` |
| Construire les objets d'après les signatures des constructeurs | `CalculateurDePrix(catalogue: Catalogue)` reçoit le `CatalogueSqlite` |
| Gérer les durées de vie | un journal pour toute l'application, une connexion (et le catalogue et le calculateur qui l'utilisent) par requête, un objet neuf à chaque demande |
| Substituer une implémentation | `CatalogueEnMemoire` (bloc 10) à la place de `CatalogueSqlite` pour un test |

#### Les durées de vie

Un conteneur décide aussi combien de temps vit chaque objet. La plupart des conteneurs offrent trois durées :

| Durée de vie | Sens | Dans bookai | C# | Spring |
|--------------|------|-------------|----|--------|
| **Singleton** | une instance pour toute l'application | le journal (logger), la configuration | `AddSingleton` | `singleton` (défaut) |
| **Scoped** (portée) | une instance par portée, le plus souvent une requête HTTP | la connexion (contexte de base de données), le catalogue, le calculateur | `AddScoped` | `request` (web) |
| **Transient** | une instance neuve à chaque demande | un objet sans état, créé à la demande | `AddTransient` | `prototype` |

![Durées de vie : le journal singleton est créé une fois au démarrage, la connexion (contexte de base de données) scoped une fois par requête HTTP, l'objet transient à chaque injection](durees-de-vie.svg)

Le journal (singleton) naît au démarrage de l'application. La connexion (scoped), tenue par un contexte de base de données, naît à chaque requête, sert tous les objets de cette requête et se ferme avec elle.
L'objet sans état (transient) est recréé à chaque injection.

Le `_CONNEXION` global, plus haut, est un choix de durée de vie fait sans le dire, et le mauvais : une connexion vit le temps d'une requête, pas de l'application. Avec un conteneur, le choix s'écrit en un endroit.
Un conteneur neuf par test redonne un état propre : l'ISBN `777` ne pose plus de conflit.

##### Règle de compatibilité des durées de vie

**Un objet ne dépend que d'objets qui vivent au moins aussi longtemps que lui.**
Du plus long au plus court : singleton, scoped, transient. La flèche de dépendance va vers la durée la plus longue ou la même.

| L'objet ci-dessous... | peut recevoir un singleton | peut recevoir un scoped | peut recevoir un transient |
|-----------------------|:--------------------------:|:-----------------------:|:--------------------------:|
| **Singleton** | oui | non | non |
| **Scoped** | oui | oui | non |
| **Transient** | oui | oui | oui |

Un transient reçoit tout : il naît à chaque demande, donc ses dépendances sont déjà vivantes.
Un singleton ne reçoit qu'un singleton : il naît le premier et meurt le dernier.

Une violation s'appelle une *captive dependency* (dépendance captive). Le plus long garde alors le plus court prisonnier, bien après sa fin prévue :

- un singleton qui reçoit un objet scoped garde le premier objet de la première requête pour toute la vie de l'application. Toutes les requêtes suivantes partagent son état, et ses ressources (connexion, transaction) ne sont jamais libérées ;
- un scoped qui reçoit un transient garde la même instance pendant toute la requête : le « à chaque demande » devient « une fois par requête ».

Dans bookai :

- la connexion, `CatalogueSqlite` et `CalculateurDePrix` sont scoped : le calculateur reçoit le catalogue, le catalogue reçoit la connexion, tous trois vivent le temps d'une requête ;
- le journal (singleton) ne peut pas recevoir la connexion (scoped). L'inverse est permis : le catalogue peut recevoir le journal ;
- si le journal a besoin d'une valeur propre à la requête (identifiant de requête, utilisateur courant), il la reçoit en paramètre de méthode, jamais par son constructeur.

Remède quand un objet long doit utiliser un objet court : lui passer la donnée en paramètre, ou lui injecter une fabrique qui crée l'objet court à chaque appel.
ASP.NET Core détecte la violation au démarrage (option `ValidateScopes`). Pour un conteneur Python, consultez sa documentation : sans vérification intégrée, la règle se contrôle à la revue, ou par un test qui construit le conteneur.

Python couvre ces durées de vie, à des degrés divers :

| Bibliothèque | Singleton | Transient | Scoped |
|--------------|-----------|-----------|--------|
| `punq` | `Scope.singleton` | `Scope.transient` (défaut) | absent : deux durées seulement |
| `injector` | `singleton` | `noscope` (défaut) | `threadlocal` : une instance par thread ; `Scope` à sous-classer pour une portée sur mesure |
| `dependency-injector` | `Singleton` | `Factory` | `ContextLocalSingleton` : une instance par contexte (`contextvars`) ; `Resource` : ouverture et fermeture d'une ressource |
| `wireup` | `lifetime="singleton"` | `lifetime="transient"` | `lifetime="scoped"`, avec `enter_scope()` |
| `dishka` | portée `APP` | `cache=False` | portées explicites : `APP`, `REQUEST`, `SESSION`… |
| `Depends` de FastAPI | `functools.lru_cache` sur la fonction | `use_cache=False` | une instance par requête (comportement par défaut) |

`lagom` offre `Singleton` ; ses objets sont transients par défaut.
Pour une application web, choisissez un conteneur doté d'une vraie portée de requête (`wireup`, `dishka`, `Depends`).

Avec `wireup`, la durée de vie se déclare sur chaque fabrique, et le domaine reste sans décorateur :

```python
@injectable(lifetime="singleton")
def journal() -> logging.Logger:
    return logging.getLogger("bookai")


@injectable(lifetime="scoped")
def connexion() -> sqlite3.Connection:
    return sqlite3.connect("bookai.db")


@injectable(lifetime="scoped")
def catalogue(connexion: sqlite3.Connection) -> Catalogue:
    return CatalogueSqlite(connexion)


@injectable(lifetime="scoped")
def calculateur(catalogue: Catalogue) -> CalculateurDePrix:
    return CalculateurDePrix(catalogue)


conteneur = wireup.create_sync_container(injectables=[journal, connexion, catalogue, calculateur])
with conteneur.enter_scope() as requete:          # une portée par requête HTTP
    prix = requete.get(CalculateurDePrix).total(livres)
```

Le journal est unique pour l'application. La connexion, le catalogue et le calculateur sont uniques dans une portée et distincts d'une portée à l'autre.

#### Les conteneurs en Python

| Bibliothèque | Principe | À savoir |
|--------------|----------|----------|
| [`dependency-injector`](https://python-dependency-injector.ets-labs.org/) | conteneur déclaratif : fournisseurs `Singleton`, `Factory`, `Configuration` | le plus connu ; `override` pour substituer un fournisseur ; le décorateur `@inject` avec `Provide[...]` lie une fonction au conteneur, à réserver aux points d'entrée |
| [`injector`](https://github.com/python-injector/injector) | inspiré de Guice (Java) : `Module`, `@provider`, `singleton` | une classe construite automatiquement doit porter `@inject` sur son `__init__` ; les méthodes `@provider` évitent ce décorateur |
| [`punq`](https://github.com/bobthemighty/punq) | minimal : `register` et `resolve` | construit les objets d'après les annotations de type, sans décorateur dans les classes |
| [`wireup`](https://github.com/maldoinc/wireup) | `@injectable` sur des fonctions-fabriques ou des classes | résolution par annotations de type |
| [`dishka`](https://github.com/reagento/dishka) | `Provider`, `@provide`, portées explicites (`APP`, `REQUEST`, …) | utile quand certains objets vivent le temps d'une requête |
| [`lagom`](https://github.com/meadsteve/lagom) | `Container`, `Singleton` | |
| `Depends` de [FastAPI](https://fastapi.tiangolo.com/tutorial/dependencies/) | injection intégrée au framework, une fonction par dépendance | `app.dependency_overrides` pour substituer ; les fonctions `Depends` forment la racine de composition de l'API (bloc 12) |

D'autres existent (`inject`, `that-depends`, `aioinject`). `pinject` (Google) n'a pas reçu de version depuis 2019.
Avant d'en adopter une, regardez la date de sa dernière version et les versions de Python prises en charge.

#### La même racine avec un conteneur

Avec `dependency-injector`, la racine est une déclaration :

```python
import logging
import sqlite3
from dependency_injector import containers, providers


class Application(containers.DeclarativeContainer):
    config = providers.Configuration()

    journal = providers.Singleton(logging.getLogger, "bookai")              # un seul journal
    connexion = providers.ContextLocalSingleton(sqlite3.connect, config.chemin)   # une connexion par contexte (requête)
    catalogue = providers.ContextLocalSingleton(CatalogueSqlite, connexion)
    calculateur = providers.ContextLocalSingleton(CalculateurDePrix, catalogue)


application = Application()
application.config.chemin.from_value(":memory:")
for isbn, prix in (("111", "12.50"), ("222", "9.90"), ("333", "15.00")):
    application.catalogue().ajouter_livre(isbn, Decimal(prix))
calculateur = application.calculateur()
```

Avec `punq`, le conteneur lit les annotations de type de `__init__`. Il suffit de dire quelle classe répond à quelle abstraction :

```python
import logging
import punq
import sqlite3


def creer_conteneur(chemin: str = ":memory:") -> punq.Container:
    conteneur = punq.Container()
    conteneur.register(logging.Logger, instance=logging.getLogger("bookai"))      # singleton : une instance enregistrée
    conteneur.register(sqlite3.Connection, factory=lambda: sqlite3.connect(chemin))   # transient : une connexion par résolution
    conteneur.register(Catalogue, CatalogueSqlite)
    conteneur.register(CalculateurDePrix)
    return conteneur


calculateur = creer_conteneur().resolve(CalculateurDePrix)
```

`punq` n'a pas de portée : la connexion est transient, et résoudre le calculateur une fois par requête donne une connexion par requête.

Pour un test, on inscrit une autre implémentation de l'abstraction. La dernière inscription l'emporte :

```python
conteneur = creer_conteneur()
conteneur.register(Catalogue, CatalogueEnMemoire)
calculateur = conteneur.resolve(CalculateurDePrix)      # reçoit le catalogue en mémoire
```

`CalculateurDePrix` garde son constructeur ordinaire et ignore la bibliothèque. Le mot `sqlite3` n'apparaît toujours
que dans la racine de composition et dans l'adaptateur.

#### Règles d'usage

1. Le conteneur se configure dans la racine de composition, c'est-à-dire au démarrage de l'application. Aucun autre module ne l'importe.
2. Les classes du domaine gardent un constructeur ordinaire. Un décorateur de la bibliothèque dans le domaine le lie à elle.
3. Aucune classe ne demande ses collaborateurs au conteneur (`conteneur.resolve(Catalogue)` dans une méthode).
   Cette pratique s'appelle le *Service Locator* (en C#, `IServiceProvider` injecté dans une classe métier). Elle ramène une dépendance cachée (bloc 6) et un accès global.
4. Le conteneur a un coût : une dépendance de plus, une résolution faite à l'exécution, des messages d'erreur propres à la bibliothèque
   quand une liaison manque. Le test d'assemblage du bloc 11 garde son intérêt : il construit le graphe réel.
5. Pour trois objets, l'assemblage à la main reste le bon choix. Le code des blocs 8 à 12 le garde.

### Exercices

1. Appliquez l'injection : supprimez `_CONNEXION` globale, passez la connexion à `CatalogueSqlite`.
2. Relancez `mutmut run`. L'ISBN `777` peut-il être inséré dans deux tests ? Pourquoi ?
3. Cherchez un autre Singleton caché dans un projet que vous connaissez (journal, configuration, horloge).
4. Réécrivez `composition.py` avec `dependency-injector` ou `punq`. Inscrivez ensuite `CatalogueEnMemoire` à la place de `CatalogueSqlite`.
   Quelle ligne change ? Quelle classe du domaine change ?
5. Choisissez une durée de vie (singleton, scoped, transient) pour le journal, la connexion, `CatalogueSqlite` et `CalculateurDePrix`. Justifiez.
   Que se passe-t-il si un singleton détient un objet scoped ?

## 8 - Abstractions et Repository

### Objectifs

- écrire une abstraction minimale avec `Protocol` ;
- appliquer l'inversion des dépendances (DIP) ;
- écrire un contrat que toute implémentation respecte (substitution de Liskov, LSP) ;
- ranger les opérations CRUD des objets du modèle derrière un Repository ;
- distinguer un Repository d'un port étroit ;
- repérer une abstraction mal faite.

Code : le port [`catalogue.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/catalogue.py) (branche `cours/blocs-5-11-refactoring-catalogue-tarification`, PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) ; le Repository [`livre_repository.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/livre_repository.py), [`livre_repository_sqlite.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/livre_repository_sqlite.py), [`emprunter_un_livre.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/emprunter_un_livre.py) (branche `cours/bloc-8-repository-livres`, PR [#21](https://github.com/M1-ICE-2026-2027/bookai-python/pull/21)).

Rappel sur `Protocol` : [spécification du typage Python](https://typing.python.org/en/latest/spec/protocol.html). Le port se vérifie par `pyright` ou `mypy`, sans héritage.

### Le besoin, rien de plus

`CalculateurDePrix` a besoin d'une chose : le prix d'un livre. L'abstraction décrit ce besoin et rien d'autre :

```python
class Catalogue(Protocol):
    """Ce dont le calcul de prix a besoin : donner le prix d'un livre."""

    def prix_du_livre(self, isbn: str) -> Decimal: ...
```

Une méthode, pas d'`ajouter_livre`. Le calculateur ne sait pas ajouter un livre,
il ne doit donc pas dépendre d'une interface qui le permet. C'est le principe de ségrégation des interfaces (ISP).

### Inversion des dépendances

Avant, le module de haut niveau (le calcul de prix) dépend du module de bas niveau (SQLite).
Après, les deux dépendent d'une abstraction que **le haut niveau possède** :

![Inversion des dépendances : avant, le calculateur importe SQLite ; après, le calculateur et l'adaptateur dépendent du port Catalogue, détenu par le domaine ; la racine de composition crée et injecte](inversion-des-dependances.svg)

L'interface `Catalogue` se trouve avec le calcul de prix, pas avec SQLite.
C'est ce qui s'appelle une **inversion** : la flèche du code source va de l'adaptateur vers le domaine.

#### IoC, DI et DIP : trois notions liées

| Sigle | Nom | Ce qu'il dit | Dans bookai |
|-------|-----|--------------|-------------|
| **DIP** | Dependency Inversion Principle | principe de conception sur le **sens des dépendances de code** : le haut niveau et le bas niveau dépendent d'une abstraction que le haut niveau possède | `CatalogueSqlite` importe le port `Catalogue` ; le domaine n'importe pas SQLite |
| **IoC** | Inversion of Control | l'objet ne crée plus ses collaborateurs ni ne pilote son assemblage : un tiers s'en charge | la racine de composition construit les objets, le calculateur les reçoit |
| **DI** | Dependency Injection | la technique la plus courante d'IoC : les dépendances arrivent par le constructeur | `CalculateurDePrix(catalogue)` |

Les trois s'emploient séparément :

- DI sans DIP : on injecte `CatalogueSqlite` (la classe concrète) dans le calculateur. Le calculateur ne crée plus sa connexion, mais il importe toujours SQLite.
- DIP sans conteneur : un assemblage à la main dans `composition.py` suffit (bloc 7).
- Un conteneur d'injection automatise l'IoC. Il ne garantit pas le DIP : celui-ci se vérifie dans les imports (bloc 13).

Le schéma sépare les deux flèches. La flèche pleine est le DIP : elle se lit dans les `import`. La flèche en pointillés est l'IoC et la DI : elle se produit à l'exécution, au démarrage de l'application.

#### Le lien avec SOLID

SOLID regroupe cinq principes de conception orientée objet (Robert C. Martin). Le bloc 8 les applique tous à la même abstraction `Catalogue` :

| Principe | Énoncé | Dans bookai | Bloc |
|----------|--------|-------------|------|
| **S** (SRP, responsabilité unique) | une classe a une seule raison de changer | le calcul de prix quitte `LibraryMember` et vit dans `CalculateurDePrix` | 5 |
| **O** (OCP, ouvert/fermé) | on étend sans modifier | un adaptateur PostgreSQL s'ajoute sans toucher au calculateur | 8, exercice final |
| **L** (LSP, substitution de Liskov) | toute implémentation convient au client | `CatalogueEnMemoire` et `CatalogueSqlite` passent le même test de contrat | 8 et 10 |
| **I** (ISP, ségrégation des interfaces) | un client ne dépend que de ce qu'il utilise | `Catalogue` n'a que `prix_du_livre` | 8 |
| **D** (DIP, inversion des dépendances) | le haut et le bas niveau dépendent d'une abstraction possédée par le haut niveau | le port `Catalogue` vit dans le domaine | 8 et 12 |

Les cinq principes s'enchaînent. Le SRP isole le calcul de prix. L'ISP réduit son besoin à une méthode. Le DIP place cette abstraction dans le domaine.
L'OCP et le LSP en sont la conséquence : l'abstraction autorise de nouvelles implémentations, et le contrat garantit qu'elles se valent.
L'architecture hexagonale (bloc 12) applique le DIP à toute l'application.
Les métriques du bloc 13 le mesurent : un domaine abstrait et stable, dont l'instabilité I est proche de 0.


### Ce que rapporte une abstraction

Une abstraction claire rapporte trois choses :

| Apport | Dans bookai |
|--------|-------------|
| Le comportement porté par les types | `prix_du_livre(isbn: str) -> Decimal` dit ce que le client reçoit. `pyright` refuse une classe qui ne le respecte pas : un `str` en retour, une méthode absente. |
| Un contrat | la signature, les erreurs levées, les cas limites : ce que toute implémentation promet et ce que tout client peut supposer. Le test de contrat du bloc 10 le vérifie. |
| Le découplage de l'implémentation | le calcul de prix ignore SQLite. On change d'adaptateur ou on met un fake sans toucher au client. |

Ces apports supposent une abstraction bien faite. « Une abstraction mal faite » liste les défauts qui les font perdre, et « Le test justifie l'abstraction » dit quand en créer une.

### Un contrat qui ne se voit pas

La signature promet un `Decimal`. Elle ne mentionne pas `LivreInconnuError`.
Le comportement pour un ISBN inconnu fait partie du contrat. Le bloc 3 a montré comment l'écrire dans la signature ;
le code des blocs 7 à 11 garde l'exception, documentée et testée. Le test de contrat du bloc 10 le fixe pour toutes les implémentations.

#### La substitution de Liskov (LSP)

Le principe de substitution de Liskov (LSP, le L de SOLID) : partout où le client attend un `Catalogue`, toute implémentation convient sans que le client le remarque.
Une implémentation respecte le contrat quand elle n'exige pas plus de ses entrées et ne promet pas moins en sortie : mêmes erreurs, mêmes garanties.

```python
class CatalogueQuiTriche:
    def __init__(self, prix: dict[str, Decimal]) -> None:
        self._prix = prix

    def prix_du_livre(self, isbn: str) -> Decimal:
        return self._prix.get(isbn, Decimal(0))      # ISBN inconnu : 0 au lieu de LivreInconnuError
```

| Implémentation | `pyright` | Test de contrat |
|----------------|-----------|-----------------|
| `prix_du_livre` rend un `str` au lieu d'un `Decimal` | refuse | |
| la méthode `prix_du_livre` est absente | refuse | |
| `CatalogueQuiTriche` ci-dessus | accepte : la signature est respectée | échoue : l'erreur attendue n'est pas levée |

Dans la branche, `CatalogueQuiTriche` vit dans [`test_catalogue_contrat.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/tests/test_catalogue_contrat.py) : son test est marqué `xfail(strict=True)`. Il échoue comme prévu, et la CI le vérifie.

Les types attrapent les écarts de signature. Le test de contrat attrape les écarts de comportement.
Ensemble ils tiennent la substitution : le client n'a jamais besoin de `isinstance` pour savoir à quelle implémentation il parle.

### Repository : les opérations CRUD sur les objets du modèle

`Catalogue` répond à une question : quel est le prix de ce livre ? Un autre besoin revient dans presque toute application :
créer, lire, modifier et supprimer les objets du modèle eux-mêmes (CRUD). Ici, des `Book` et des `LibraryMember`.
Le patron **Repository** range ces opérations derrière une interface qui ressemble à une collection d'objets du domaine.
Le domaine écrit `livres.ajouter(livre)` comme il le ferait sur une liste. Il ignore si la collection vit en mémoire, dans SQLite, dans PostgreSQL ou dans un fichier.
L'infrastructure de persistance peut être un SGBD, un fichier ou un service distant : le port reste le même.

Sources : [Repository](https://martinfowler.com/eaaCatalog/repository.html) dans le catalogue de Martin Fowler
(*Patterns of Enterprise Application Architecture*, 2002), *Domain-Driven Design* d'Eric Evans (2003),
et le chapitre 2 d'[*Architecture Patterns with Python*](https://www.cosmicpython.com/book/chapter_02_repository.html) (Harry Percival et Bob Gregory), qui le traite en Python.

#### Le point de départ dans bookai

`Library` garde deux listes et propose `add_book()` et `books()`. C'est déjà un dépôt de livres, improvisé et limité à la mémoire.
Le bloc 5 demandait ce qu'on ferait de `books()` et `members()` : le Repository en est une réponse.
Le jour où les livres doivent survivre au programme, deux voies s'offrent :

- le domaine appelle SQL : on retrouve `_CONNEXION`, la dépendance cachée et le test impossible (blocs 6 et 7) ;
- le domaine appelle un repository : la dépendance se voit dans le constructeur, elle est abstraite, elle se remplace.

#### Le port

```python
@dataclass(frozen=True)
class LivreDejaPresent:
    isbn: str


@dataclass(frozen=True)
class LivreAbsent:
    isbn: str


@dataclass(frozen=True)
class PersistanceIndisponible:
    raison: str


class LivreRepository(Protocol):
    """Les livres du domaine, vus comme une collection.

    Aucune exception ne sort du port : chaque opération rend un `Resultat` (bloc 3).
    `ajouter` et `mettre_a_jour` rendent le livre enregistré.
    """

    def ajouter(self, livre: Book) -> Resultat[Book, LivreDejaPresent | PersistanceIndisponible]: ...
    def trouver(self, isbn: str) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]: ...
    def lister(self) -> Resultat[Sequence[Book], PersistanceIndisponible]: ...
    def mettre_a_jour(self, livre: Book) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]: ...
    def supprimer(self, isbn: str) -> Resultat[None, LivreAbsent | PersistanceIndisponible]: ...
```

Les quatre opérations CRUD sont là : créer (`ajouter`), lire (`trouver`, `lister`), modifier (`mettre_a_jour`), supprimer (`supprimer`).
Cinq règles de conception :

1. Le vocabulaire est celui du métier. On ne voit ni `execute(sql)`, ni `commit`, ni `Session`.
2. Le port échange des objets du domaine (`Book`). Les lignes, les dictionnaires et les objets d'ORM restent dans l'adaptateur.
3. Le port appartient au domaine, comme `Catalogue` (inversion des dépendances, plus haut).
4. Le contrat se lit dans les types (bloc 3) : chaque opération rend un `Resultat`, et la signature liste les erreurs possibles.
   `LivreDejaPresent`, `LivreAbsent` sont des cas métier. `PersistanceIndisponible` couvre la panne de l'infrastructure (base inaccessible, disque plein).
   Aucune exception ne franchit le port, y compris celles de la technique. Un test de contrat fixe ce comportement (bloc 10).
5. `ajouter` et `mettre_a_jour` rendent le livre enregistré, dans un `Ok`. L'appelant reçoit l'objet tel que le dépôt le conserve, sans relire `trouver`.

#### L'adaptateur SQLite

```python
def creer_schema(connexion: sqlite3.Connection) -> Resultat[None, PersistanceIndisponible]:
    try:
        connexion.execute(
            "CREATE TABLE IF NOT EXISTS fiche_livre ("
            "isbn TEXT PRIMARY KEY, titre TEXT NOT NULL, auteur TEXT NOT NULL, "
            "annee INTEGER NOT NULL, disponible INTEGER NOT NULL)"
        )
    except sqlite3.Error as erreur:
        return Err(PersistanceIndisponible(str(erreur)))
    return Ok(None)


class LivreRepositorySqlite:
    def __init__(self, connexion: sqlite3.Connection) -> None:
        self._connexion = connexion

    def ajouter(self, livre: Book) -> Resultat[Book, LivreDejaPresent | PersistanceIndisponible]:
        try:
            self._connexion.execute(
                "INSERT INTO fiche_livre VALUES (?, ?, ?, ?, ?)",
                (livre.isbn(), livre.title(), livre.author(), livre.year(), livre.is_available()),
            )
        except sqlite3.IntegrityError:
            return Err(LivreDejaPresent(livre.isbn()))
        except sqlite3.Error as erreur:
            return Err(PersistanceIndisponible(str(erreur)))
        return Ok(livre)

    def trouver(self, isbn: str) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        try:
            ligne = self._connexion.execute(
                "SELECT titre, auteur, annee, disponible FROM fiche_livre WHERE isbn = ?", (isbn,)
            ).fetchone()
        except sqlite3.Error as erreur:
            return Err(PersistanceIndisponible(str(erreur)))
        if ligne is None:
            return Err(LivreAbsent(isbn))
        return Ok(_en_livre(isbn, *ligne))

    def lister(self) -> Resultat[Sequence[Book], PersistanceIndisponible]:
        try:
            lignes = self._connexion.execute(
                "SELECT isbn, titre, auteur, annee, disponible FROM fiche_livre ORDER BY isbn"
            ).fetchall()
        except sqlite3.Error as erreur:
            return Err(PersistanceIndisponible(str(erreur)))
        return Ok(tuple(_en_livre(*ligne) for ligne in lignes))

    def mettre_a_jour(self, livre: Book) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        try:
            curseur = self._connexion.execute(
                "UPDATE fiche_livre SET titre = ?, auteur = ?, annee = ?, disponible = ? "
                "WHERE isbn = ?",
                (livre.title(), livre.author(), livre.year(), livre.is_available(), livre.isbn()),
            )
        except sqlite3.Error as erreur:
            return Err(PersistanceIndisponible(str(erreur)))
        return Err(LivreAbsent(livre.isbn())) if curseur.rowcount == 0 else Ok(livre)

    def supprimer(self, isbn: str) -> Resultat[None, LivreAbsent | PersistanceIndisponible]:
        try:
            curseur = self._connexion.execute("DELETE FROM fiche_livre WHERE isbn = ?", (isbn,))
        except sqlite3.Error as erreur:
            return Err(PersistanceIndisponible(str(erreur)))
        return Err(LivreAbsent(isbn)) if curseur.rowcount == 0 else Ok(None)


def _en_livre(isbn: str, titre: str, auteur: str, annee: int, disponible: int) -> Book:
    livre = Book(titre, auteur, annee, isbn)
    if not disponible:
        livre.borrow()
    return livre
```

L'adaptateur est le seul endroit qui connaît le schéma, le SQL et la correspondance entre une ligne et un objet (`_en_livre`).
Il traduit les erreurs techniques en valeurs : `sqlite3.IntegrityError` devient `Err(LivreDejaPresent)`, toute autre `sqlite3.Error` devient `Err(PersistanceIndisponible)`.
Le domaine ne voit jamais `sqlite3`, ni une exception de `sqlite3`.
La création de la table sort du constructeur, qui ne fait plus rien d'autre que ranger la connexion : `creer_schema` rend elle aussi un `Resultat`.
La racine de composition (`creer_repository` dans la branche) l'appelle au démarrage. Une base inaccessible y arrête le programme, car l'application ne peut pas démarrer sans elle.
Une ligne corrompue qui romprait un invariant de `Book` reste une exception : c'est un défaut des données ou du programme, pas un cas attendu (bloc 3).

#### Le cas d'usage qui reçoit le repository

```python
class EmprunterUnLivre:
    def __init__(self, livres: LivreRepository) -> None:     # injection par le constructeur (bloc 7)
        self._livres = livres

    def executer(self, isbn: str) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        return self._livres.trouver(isbn).and_then(self._emprunter)

    def _emprunter(self, livre: Book) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        livre.borrow()
        return self._livres.mettre_a_jour(livre)
```

La racine de composition choisit l'adaptateur et crée le schéma : `EmprunterUnLivre(creer_repository(connexion))` à la main,
ou `conteneur.register(LivreRepository, factory=...)` avec `punq`. Un test passe `LivreRepositoryEnMemoire` (bloc 10).

L'erreur de `trouver` traverse `and_then` sans exécuter l'emprunt (bloc 3) : le cas d'usage n'a ni `if`, ni `try`. Il rend le livre emprunté, tel que le dépôt l'a enregistré.

Le livre rendu par `trouver` est reconstruit à partir des données conservées par l'infrastructure de persistance. Sans `mettre_a_jour`, l'emprunt serait perdu.
Le bloc 10 en fait un test.

#### Repository, port étroit ou DAO

| | Repository | Port étroit | DAO |
|-|------------|-------------|-----|
| Question posée | « garde ces objets du modèle » | « donne-moi cette information » | « lis et écris cette table » |
| Opérations | CRUD, en vocabulaire du domaine | une ou deux lectures, dimensionnées par le client | CRUD calqué sur les colonnes |
| Rend | des objets du domaine | une valeur ou un petit objet | des lignes ou des objets de transfert |
| Dans bookai | `LivreRepository` | `Catalogue` | — |

Règle de décision : une opération CRUD sur un objet du modèle passe par un Repository.
Une question posée à une donnée qui n'est pas un objet du modèle (prix, taux, heure) passe par un port étroit.
Le DAO de l'époque J2EE ressemble au Repository. La différence tient au vocabulaire et au type rendu : le DAO parle de tables, le Repository parle du domaine.

Un repository par objet racine du modèle (`Book`, puis `LibraryMember`) : `MembreRepository` suit le même schéma.
Le découpage des tables n'entre pas en compte.

#### Pièges

1. Le repository générique (`Repository[T]` avec `get_all()` et `find(filtre)`) laisse passer les filtres de la technique et ne dit rien du métier.
   Préférez un port par objet racine, avec les méthodes dont le domaine se sert.
2. Rendre des objets d'ORM : le domaine dépend de l'ORM malgré le port.
3. Placer une règle métier dans l'adaptateur (refuser un emprunt, par exemple) : elle disparaît avec lui. Les règles restent dans le domaine.
4. Multiplier `trouver_par_auteur_et_annee_et_…`. Les recherches et les rapports relèvent d'un port de lecture dédié, qui rend des résumés.
5. Un fake qui rend la même instance accepte des modifications que SQLite perd (bloc 10).

#### Le Repository et les autres blocs

| Bloc | Le Repository y apparaît comme |
|------|--------------------------------|
| 6 Dépendances | la dépendance de comportement vers l'infrastructure de persistance, visible dans le constructeur |
| 7 Injection | un collaborateur reçu par le constructeur ; la racine de composition choisit l'adaptateur |
| 8 Abstractions | un port détenu par le domaine, avec des adaptateurs qui en dépendent (DIP) |
| 9 Découplage | le niveau « abstrait » : le domaine ignore `sqlite3`, le schéma et la correspondance ligne ↔ objet |
| 10 Testabilité | un fake en mémoire pour les tests unitaires, un test de contrat sur tous les adaptateurs, Testcontainers pour le vrai SGBD |
| 11 Catégories de tests | le cas d'usage avec le fake est un test unitaire social ; l'adaptateur SQLite relève de l'intégration |
| 12 Architecture hexagonale | le port sortant de persistance de l'hexagone. La VSA (découpage par fonctionnalité) laisse chaque tranche choisir : son propre port, ou un accès direct à l'infrastructure de persistance |

### Une abstraction mal faite

Quatre défauts font perdre à une abstraction ses apports :

| Défaut | Effet | Dans bookai |
|--------|-------|-------------|
| Elle viole la substitution (LSP) | le client doit connaître l'implémentation (`isinstance`) : l'abstraction ne sert plus | un catalogue qui rend `Decimal(0)` pour un ISBN inconnu |
| Elle laisse fuir l'implémentation | les clients dépendent de la technique : le découplage disparaît | un port avec `execute(sql)`, ou qui rend des lignes |
| Elle est trop large (ISP) | des implémentations lèvent `NotImplementedError`, autre violation de LSP | un `Catalogue` doté de `ajouter_livre`, `supprimer`, `exporter`, que le calcul de prix n'utilise pas |
| Aucun test ne la justifie | sa forme n'est vérifiée par rien : elle se fige sur une supposition et se refait au premier vrai besoin | un `Protocol` sans test qui le réclame : ni doublure dans un test solitaire, ni deuxième implémentation dans un test de contrat |

Les trois premiers défauts se corrigent par la conception. Le quatrième se règle par les tests.

### Le test justifie l'abstraction

Une abstraction se justifie par un test qui en a besoin. Le bloc 6 a donné la méthode : pour chaque collaborateur, dire si un test social est possible.
Fowler décrit le test social comme un test où la classe travaille avec ses vrais collaborateurs ([UnitTest](https://martinfowler.com/bliki/UnitTest.html)).

| Collaborateur | Test social possible ? | Abstraction |
|---------------|------------------------|-------------|
| `Book` | oui : objet en mémoire, déterministe, rapide | aucune. Le test utilise le vrai `Book`. |
| `prix_du_livre` (infrastructure de persistance, état partagé) | non : le test ne choisit pas ses données | oui. `Catalogue` donne sa place à un stub ou à un fake. |
| L'horloge (un futur calcul de retard d'emprunt) | non : le résultat change à chaque exécution | oui. Un port `Horloge` reçoit un fake qui rend l'heure voulue (bloc 10, exercice 1). |

Le raisonnement tient en deux cas :

- Le test social est possible, rapide et déterministe. Rien ne demande de remplacer le collaborateur, donc rien ne demande d'abstraction.
  Une interface devant `Book` ne servirait à aucun test.
- Le collaborateur est gênant (*awkward*, dit Fowler) : infrastructure de persistance, réseau, horloge, état partagé.
  Le test social devient impossible ou fragile. Le test doit poser un remplaçant à cet endroit, et un remplaçant a besoin d'une abstraction à substituer.

L'abstraction apparaît donc à la frontière que le test social ne peut pas franchir. Trois sortes de tests la justifient, et la vérifient :

| Test | Ce qu'il justifie |
|------|-------------------|
| Test solitaire avec une doublure (stub, espion) | l'existence du port : la doublure s'y branche |
| Test social avec un fake en mémoire | une seconde implémentation, utilisable par beaucoup de tests |
| Test de contrat sur toutes les implémentations | le contrat : le fake et l'adaptateur réel se substituent l'un à l'autre (LSP) |

En pratique, on écrit le test d'abord. Le test social de `CalculateurDePrix` avec de vrais `Book` s'écrit sans abstraction.
Le test du prix ne peut pas choisir ses données et dépend de SQLite : c'est lui qui fait naître `Catalogue`. Le test de contrat vient ensuite, quand le fake apparaît.
Un `Protocol` que ni un test solitaire, ni un test de contrat n'exerce se devine : rien ne dit qu'il a la bonne forme.

Trois règles résument la décision :

1. Un test la réclame : un test solitaire a besoin d'une doublure, ou un test de contrat tourne sur deux implémentations. Ici : SQLite et la version en mémoire des tests.
2. Le collaborateur refuse le test social : il sort du processus (base de données, réseau, horloge, système de fichiers) ou son état est partagé.
3. Le contrat est clair : on sait écrire ce que toute implémentation promet.

`Book` n'a pas besoin d'interface : il appartient au domaine. Sa persistance en reçoit une, le Repository.

Le Repository applique ces règles aux objets du modèle. Il en faut un dès que le domaine lit ou écrit ces objets dans une infrastructure de persistance (base de données, fichier, service distant).
Un domaine qui garde ses objets en mémoire, comme la `Library` actuelle, n'en a pas besoin.

Avec un ORM, la `Session` de SQLAlchemy tient déjà le rôle d'une collection d'objets et d'une unité de travail.
Un repository par-dessus apporte l'indépendance vis-à-vis de l'ORM et le fake en mémoire. Il se justifie quand le domaine doit ignorer l'ORM,
ou quand les tests veulent un fake. Si le domaine accepte de dépendre de l'ORM, la `Session` joue déjà le rôle d'abstraction.

### Exercices

1. Écrivez un `Protocol` pour la remise : `ReglesDeRemise` avec une méthode `appliquer(livres) -> Decimal`.
   Faut-il le créer maintenant ? Écrivez d'abord un test social avec la vraie règle, puis appliquez les trois règles.
2. Écrivez `MembreRepository` pour `LibraryMember` (ajouter, trouver par `member_id`, lister, supprimer). Que devient `Library` ?
3. Classez ces besoins : repository, port étroit ou aucun port. « Le prix d'un livre », « enregistrer un nouveau livre »,
   « le taux de TVA du jour », « supprimer un membre », « l'heure courante ».
4. Donnez une implémentation de `LivreRepository` qui respecte la signature et viole la substitution (indice : `supprimer` d'un ISBN absent rend `Ok(None)` au lieu de `Err(LivreAbsent(...))`).
   `pyright` l'accepte-t-il ? Quel test de contrat la refuse ?

## 9 - Découplage

### Objectifs

- identifier ce qui lie deux modules ;
- réduire le couplage par abstraction, paramètre et événement ;
- connaître la loi de Déméter.

Code, branche `cours/blocs-5-11-refactoring-catalogue-tarification` (PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) : le graphe d'imports de l'exercice se lit dans `src/bookai/`.

### Niveaux de couplage, du plus fort au plus faible

| Niveau | Exemple |
|--------|---------|
| Contenu | un module modifie l'état interne d'un autre |
| Global | les deux lisent une variable globale (`_CONNEXION`) |
| Concret | un module appelle une classe ou fonction précise |
| Abstrait | un module appelle une interface |
| Message | un module publie un événement, un autre le reçoit |

Le refactoring du bloc 7 fait passer `calculator()` du niveau **global** au niveau **abstrait**.

### Trois leviers

1. **Dépendre d'une abstraction** (bloc 8) : on change l'implémentation sans toucher au client.
   Exemple : `EmprunterUnLivre` dépend de `LivreRepository`, jamais de `sqlite3`.
2. **Passer les données en paramètre** : `total(livres)` reçoit la liste au lieu de lire `self._borrowed_books`.
   Le calculateur ne connaît plus `LibraryMember`.
3. **Publier un événement** quand plusieurs réactions sont possibles. Exemple : après un emprunt, facturer et avertir.
   Chaque réaction s'abonne. L'émetteur ne les connaît pas. Ce levier ajoute une indirection : à réserver aux cas qui le justifient.

### Loi de Déméter

Un objet ne parle qu'à ses voisins immédiats. `membre.borrowed_books()[0].isbn()` traverse deux objets.
Chaque point supplémentaire lie le code appelant à la structure de plusieurs classes.

Lecture : [Long Chains Of Collaborations](https://dev.to/mcsee/code-smell-08-long-chains-of-collaborations-30c3), n° 8 de la série Code Smell.

### Stabilité

Un module doit dépendre de modules plus stables que lui. `Catalogue` (une méthode) change rarement.
`sqlite3` et le schéma SQL changent plus souvent. La flèche va du changeant vers le stable.

### Exercice

Dessinez le graphe d'imports après le refactoring. Qu'est-ce qui dépend de `sqlite3` ? Qu'est-ce qui dépend de `catalogue.py` ?

## 10 - Testabilité : bouchons, espions, mocks, fakes, Testcontainers

### Objectifs

- nommer les cinq doublures de test ;
- choisir la doublure adaptée ;
- écrire un test de contrat ;
- savoir quand lancer une vraie base de données avec Testcontainers.

Code : [`catalogue_memoire.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/src/bookai/catalogue_memoire.py), [`test_tarif.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/tests/test_tarif.py), [`test_catalogue_contrat.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/tests/test_catalogue_contrat.py) (branche `cours/blocs-5-11-refactoring-catalogue-tarification`, PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) ; [`livre_repository_memoire.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/livre_repository_memoire.py), [`test_livre_repository_contrat.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/tests/test_livre_repository_contrat.py) (branche `cours/bloc-8-repository-livres`, PR [#21](https://github.com/M1-ICE-2026-2027/bookai-python/pull/21)).

### Vocabulaire

Gerard Meszaros distingue les doublures de test (*test doubles*). Martin Fowler en reprend la classification dans
*Mocks Aren't Stubs*.

| Doublure | Rôle | Vérifie |
|----------|------|---------|
| **Dummy** | remplit un paramètre obligatoire, jamais utilisé | rien |
| **Stub** (bouchon) | renvoie des réponses fixes | l'état du résultat |
| **Spy** (espion) | enregistre les appels pour les relire après | les appels, après coup |
| **Mock** | porte lui-même l'attente et la vérifie | les appels, avec attente déclarée |
| **Fake** | implémentation simplifiée mais fonctionnelle | l'état du résultat |

### Le catalogue sous cinq formes

Le constructeur de `CalculateurDePrix` accepte n'importe quel catalogue. Chaque doublure sert un but.

**Stub** : une réponse fixe, indépendante de l'ISBN.

```python
class CatalogueBouchon:
    def __init__(self, prix: str = "10") -> None:
        self._prix = Decimal(prix)

    def prix_du_livre(self, isbn: str) -> Decimal:
        return self._prix

def test_total_avec_bouchon_ne_depend_pas_des_isbn() -> None:
    calculateur = CalculateurDePrix(CatalogueBouchon())

    # 10 + (10 + 1/10) = 20.10
    assert calculateur.total([livre("a"), livre("b")]) == Decimal("20.10")
```

**Spy** : on relit les appels.

```python
class CatalogueEspion:
    def __init__(self) -> None:
        self.isbn_demandes: list[str] = []

    def prix_du_livre(self, isbn: str) -> Decimal:
        self.isbn_demandes.append(isbn)
        return Decimal("1")

def test_total_interroge_le_catalogue_une_fois_par_livre_dans_l_ordre() -> None:
    espion = CatalogueEspion()

    CalculateurDePrix(espion).total([livre("a"), livre("b"), livre("c")])

    assert espion.isbn_demandes == ["a", "b", "c"]
```

**Mock** : la bibliothèque standard fournit `unittest.mock`.

```python
from unittest.mock import create_autospec

def test_total_avec_mock_verifie_l_appel() -> None:
    catalogue = create_autospec(Catalogue, instance=True)
    catalogue.prix_du_livre.return_value = Decimal("5")

    assert CalculateurDePrix(catalogue).total([livre("x")]) == Decimal("5")
    catalogue.prix_du_livre.assert_called_once_with("x")
```

`create_autospec` copie la signature du `Protocol` : un appel avec de mauvais arguments échoue.

**Fake** : un vrai catalogue, sans base de données.

```python
class CatalogueEnMemoire:
    def __init__(self, prix: dict[str, Decimal] | None = None) -> None:
        self._prix = dict(prix or {})

    def ajouter_livre(self, isbn: str, prix: Decimal) -> None:
        self._prix[isbn] = prix

    def prix_du_livre(self, isbn: str) -> Decimal:
        if isbn not in self._prix:
            raise LivreInconnuError(isbn)
        return self._prix[isbn]
```

Un fake reproduit le **comportement** (erreur pour un ISBN inconnu). Un stub renvoie une réponse. C'est la différence qui compte.

### Quelle doublure choisir

![Mème des deux boutons : un homme en sueur hésite entre « Integration tests » et « Mocking functions »](https://miro.medium.com/v2/resize:fit:1280/0*yc9RjUM_HYD8LRLk)

*Source : [Fakes vs Stubs & Mocks in Software Integration Testing](https://zhiminzhan.medium.com/fakes-vs-stubs-mocks-in-software-integration-testing-81db2753b358), Zhimin Zhan.*

Le dilemme est courant. Le tableau suivant le tranche selon ce que le test doit vérifier.

| Situation | Doublure |
|-----------|----------|
| Le test vérifie un calcul, la source du prix importe peu | Stub |
| Le test vérifie une interaction (qui appelle quoi, combien de fois) | Spy ou Mock |
| Beaucoup de tests, un comportement réaliste est nécessaire | Fake |
| Le test doit exécuter la vraie technologie | Aucune : vrai adaptateur, voire Testcontainers |

Piège des mocks : un test qui vérifie surtout les appels est couplé à l'implémentation.
Un refactoring qui garde le comportement le casse. Préférez le stub ou le fake quand l'état suffit.

Lecture : [Mocking Business](https://dev.to/mcsee/code-smell-30-mocking-business-3glm), n° 30 de la série Code Smell.

#### Ne mockez pas ce qui ne vous appartient pas

Principe ancien, repris par Hynek Schlawack dans [« Don't Mock What You Don't Own » in 5 Minutes](https://hynek.me/articles/what-to-mock-in-5-mins/) : une doublure remplace un objet du domaine, jamais celui d'une bibliothèque tierce.
Posséder un objet et posséder son API d'usage sont deux choses distinctes. `sqlite3.Connection` appartient à la bibliothèque standard. `LivreRepository` appartient au domaine.

Dans son exemple, une fonction métier reçoit un client HTTP. Tester le cas « aucun dépôt » demande trois mocks imbriqués qui reproduisent l'API du client (`get`, puis `Response`, puis `json`). L'intention du test se noie dans le décor, et le test casse dès que la bibliothèque change.
Une façade fine règle le problème : une classe de deux méthodes que le code métier appelle. Le test ne mocke plus qu'un objet, en une ligne, et le code métier devient plus clair.

Dans bookai, cette façade existe : c'est le port `LivreRepository` (bloc 8).

| Test | Doublure | Verdict |
|------|----------|---------|
| `EmprunterUnLivre` avec un mock de `sqlite3.Connection` | trois niveaux de mocks sur `execute`, `fetchone`, `Row` | fragile, le test épouse le SQL |
| `EmprunterUnLivre` avec `LivreRepositoryEnMemoire` | un fake de l'API que nous possédons | lisible, stable |
| `LivreRepositorySqlite` face à une vraie base | aucune : SQLite en mémoire | la couche mince se teste avec la vraie technologie |

Deux conséquences :
- l'adaptateur SQLite reste simple (peu de conditions, peu de boucles), puisqu'aucun test unitaire ne le couvre en isolation. Le test de contrat le vérifie contre la vraie base ;
- Hynek préfère les fakes vérifiés aux mocks. Le fake de `LivreRepository`, qui passe le même test de contrat que l'adaptateur SQLite, en est un.

Le principe est une heuristique. Exception courante : simuler une erreur difficile à provoquer pour de vrai (délai dépassé, base inaccessible). Un double de la bibliothèque tierce se justifie alors, au plus près de l'adaptateur.

### Test de contrat

Le fake peut mentir. Un test de contrat s'exécute sur toutes les implémentations de `Catalogue` :

```python
@pytest.fixture(params=[fabrique_en_memoire, fabrique_sqlite], ids=["fake", "sqlite"])
def catalogue(request: pytest.FixtureRequest) -> CatalogueEnMemoire | CatalogueSqlite:
    fabrique: Callable[[], CatalogueEnMemoire | CatalogueSqlite] = request.param
    return fabrique()

def test_retrouve_le_prix_ajoute(catalogue: CatalogueEnMemoire | CatalogueSqlite) -> None:
    catalogue.ajouter_livre("777", Decimal("4.20"))
    assert catalogue.prix_du_livre("777") == Decimal("4.20")

def test_isbn_inconnu_leve_une_erreur(catalogue: Catalogue) -> None:
    with pytest.raises(LivreInconnuError, match="999"):
        catalogue.prix_du_livre("999")
```

Chaque test s'exécute deux fois : sur le fake et sur SQLite. Si le fake diverge de SQLite, un test échoue.
`fabrique_sqlite` crée une connexion neuve à chaque appel : plus d'état partagé, plus de conflit sur l'ISBN `777`.

### Test de contrat d'un Repository

Les opérations CRUD d'un Repository se testent de la même façon : un jeu de tests, exécuté sur le fake et sur SQLite.
Le fake range des copies des livres, comme SQLite rend des lignes neuves :

```python
class LivreRepositoryEnMemoire:
    def __init__(self) -> None:
        self._livres: dict[str, Book] = {}

    def ajouter(self, livre: Book) -> Resultat[Book, LivreDejaPresent | PersistanceIndisponible]:
        if livre.isbn() in self._livres:
            return Err(LivreDejaPresent(livre.isbn()))
        self._livres[livre.isbn()] = copy.copy(livre)
        return Ok(copy.copy(livre))

    def trouver(self, isbn: str) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        livre = self._livres.get(isbn)
        return Err(LivreAbsent(isbn)) if livre is None else Ok(copy.copy(livre))

    def lister(self) -> Resultat[Sequence[Book], PersistanceIndisponible]:
        return Ok(tuple(copy.copy(self._livres[isbn]) for isbn in sorted(self._livres)))

    def mettre_a_jour(self, livre: Book) -> Resultat[Book, LivreAbsent | PersistanceIndisponible]:
        if livre.isbn() not in self._livres:
            return Err(LivreAbsent(livre.isbn()))
        self._livres[livre.isbn()] = copy.copy(livre)
        return Ok(copy.copy(livre))

    def supprimer(self, isbn: str) -> Resultat[None, LivreAbsent | PersistanceIndisponible]:
        if isbn not in self._livres:
            return Err(LivreAbsent(isbn))
        del self._livres[isbn]
        return Ok(None)
```

Le test de contrat :

```python
@pytest.fixture(params=[fabrique_en_memoire, fabrique_sqlite], ids=["fake", "sqlite"])
def livres(request: pytest.FixtureRequest) -> LivreRepository:
    fabrique: Callable[[], LivreRepository] = request.param
    return fabrique()

def test_isbn_absent_rend_une_erreur(livres: LivreRepository) -> None:
    assert livres.trouver("999") == Err(LivreAbsent("999"))

def test_ajouter_deux_fois_le_meme_isbn_rend_une_erreur(livres: LivreRepository) -> None:
    livres.ajouter(Book("Dune", "Herbert", 1965, "111"))
    assert livres.ajouter(Book("Dune", "Herbert", 1965, "111")) == Err(LivreDejaPresent("111"))

def test_ajouter_rend_le_livre_ajoute(livres: LivreRepository) -> None:
    resultat = livres.ajouter(Book("Dune", "Herbert", 1965, "111"))
    assert isinstance(resultat, Ok)
    assert resultat.valeur.isbn() == "111"

def test_mettre_a_jour_rend_le_livre_modifie(livres: LivreRepository) -> None:
    livres.ajouter(Book("Dune", "Herbert", 1965, "111"))
    trouve = livres.trouver("111")
    assert isinstance(trouve, Ok)
    trouve.valeur.borrow()
    resultat = livres.mettre_a_jour(trouve.valeur)
    assert isinstance(resultat, Ok)
    assert not resultat.valeur.is_available()

def test_supprimer_un_isbn_absent_rend_une_erreur(livres: LivreRepository) -> None:
    assert livres.supprimer("999") == Err(LivreAbsent("999"))

def test_mettre_a_jour_conserve_l_etat(livres: LivreRepository) -> None:
    livres.ajouter(Book("Dune", "Herbert", 1965, "111"))
    trouve = livres.trouver("111")
    assert isinstance(trouve, Ok)
    trouve.valeur.borrow()
    livres.mettre_a_jour(trouve.valeur)
    relu = livres.trouver("111")
    assert isinstance(relu, Ok)
    assert not relu.valeur.is_available()

def test_modifier_sans_mettre_a_jour_ne_change_rien(livres: LivreRepository) -> None:
    livres.ajouter(Book("Dune", "Herbert", 1965, "111"))
    trouve = livres.trouver("111")
    assert isinstance(trouve, Ok)
    trouve.valeur.borrow()
    relu = livres.trouver("111")
    assert isinstance(relu, Ok)
    assert relu.valeur.is_available()
```

Le test `test_modifier_sans_mettre_a_jour_ne_change_rien` attrape un défaut classique des fakes. Un fake qui stocke et rend la même instance de `Book` voit `livre.borrow()` dans son dictionnaire,
sans `mettre_a_jour`. SQLite relit une ligne neuve et ne le voit pas. Avec ce fake, le test échoue sur `[fake]` et réussit sur `[sqlite]` :
le contrat a trouvé la divergence.

Un test propre à SQLite vérifie qu'une panne de la base devient un `Err` :

```python
def test_base_fermee_rend_persistance_indisponible() -> None:
    connexion = sqlite3.connect(":memory:")
    depot = LivreRepositorySqlite(connexion)
    connexion.close()
    resultat = depot.lister()
    assert isinstance(resultat, Err)
    assert isinstance(resultat.erreur, PersistanceIndisponible)
```

### Testcontainers

Une base de données SQLite en mémoire est elle-même une doublure légère. Elle se comporte comme SQLite, pas comme PostgreSQL.
Quand la production tourne sur PostgreSQL, le test d'intégration doit utiliser PostgreSQL.
[Testcontainers](https://testcontainers.com/) démarre un vrai conteneur Docker pour la durée des tests.

Esquisse (démonstration à lancer avec Docker, non incluse dans le dépôt) :

```python
import pytest
from collections.abc import Iterator

from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def url_postgres() -> Iterator[str]:
    with PostgresContainer("postgres:16") as postgres:
        yield postgres.get_connection_url()
```

Le conteneur démarre une fois par session de test. Chaque test crée ensuite sa propre table ou son propre schéma.
Prix : quelques secondes de démarrage et Docker disponible, y compris dans la CI.

Règle pratique :

| Niveau | Outil |
|--------|-------|
| Logique de calcul | stub ou fake, quelques millisecondes |
| Adaptateur SQLite | vrai SQLite en mémoire |
| Adaptateur PostgreSQL | Testcontainers |

Le test de contrat du Repository est la cible naturelle : on ajoute une `fabrique_postgres` aux paramètres de la fixture.

### Exercices

1. Écrivez un fake d'horloge (`Horloge` avec `maintenant()`). Pour quel test de `bookai` serait-il utile ?
2. Cassez volontairement `CatalogueEnMemoire` (il renvoie `Decimal(0)` pour un ISBN inconnu). Quels tests de contrat échouent ?
3. Remplacez le mock du bloc par un stub. Que perdez-vous ? Qu'y gagnez-vous ?
4. Ajoutez `lister_disponibles()` au port `LivreRepository`. Quels fichiers changent ? Quels tests de contrat ajoutez-vous ?

## 11 - Tests unitaires, sociaux et d'intégration

### Objectifs

- distinguer test unitaire solitaire, test unitaire social et test d'intégration ;
- placer chaque test de bookai dans une catégorie ;
- relire le résultat de mutation après le refactoring.

Code, branche `cours/blocs-5-11-refactoring-catalogue-tarification` (PR [#20](https://github.com/M1-ICE-2026-2027/bookai-python/pull/20)) : le dossier [`tests/`](https://github.com/M1-ICE-2026-2027/bookai-python/tree/cours/blocs-5-11-refactoring-catalogue-tarification/tests), la configuration `[tool.mutmut]` de [`pyproject.toml`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/blocs-5-11-refactoring-catalogue-tarification/pyproject.toml). Le premier commit donne l'état « avant tests ciblés », le deuxième l'état « après ».

### Trois catégories

Martin Fowler distingue deux manières d'écrire un test unitaire ([UnitTest](https://martinfowler.com/bliki/UnitTest.html)) :

| Type | Principe | Doublures |
|------|----------|-----------|
| **Solitaire** | la classe testée est isolée de tous ses collaborateurs | stubs, mocks |
| **Social** | la classe testée travaille avec ses vrais collaborateurs proches | fakes, objets réels |
| **Intégration** | plusieurs composants, dont une technologie réelle | aucune sur la technologie testée |

Les deux premiers tournent en mémoire, en millisecondes. Le troisième franchit une frontière (base de données, réseau, fichier).

La définition courante du test unitaire (par exemple [AWS, « Qu'est-ce que les tests d'unités ? »](https://aws.amazon.com/fr/what-is/unit-testing/)) correspond au type solitaire : on teste la plus petite unité de code, de façon isolée, et on remplace par des stubs les bases de données, objets ou communications réseau. Elle propose quatre axes pour choisir les cas de test :

| Axe AWS | Exemple bookai |
|---------|----------------|
| contrôles logiques (tous les chemins) | les tranches de remise, la taxe sur le premier livre |
| contrôles des limites (typique, bord, invalide) | le nombre de livres à la limite de la remise (`NB_LIVRES_SANS_REMISE`) |
| gestion des erreurs | `Err(LivreAbsent)`, `Err(LivreDejaPresent)` (bloc 8) |
| contrôles orientés objet (l'état change correctement) | `test_mettre_a_jour_rend_le_livre_modifie` (bloc 10) |

Le test de mutation (blocs 0 et 1) mesure si ces cas existent vraiment : un mutant survivant désigne un axe oublié.

Le choix entre solitaire et social décide des abstractions nécessaires (bloc 8) : un collaborateur qui accepte un test social n'a pas besoin d'interface.

### Les tests de bookai après refactoring

| Test | Type | Pourquoi |
|------|------|----------|
| `test_total_avec_bouchon_ne_depend_pas_des_isbn` | unitaire solitaire | le catalogue est remplacé par un stub |
| `test_total_interroge_le_catalogue...` (espion), mock | unitaire solitaire | l'interaction est vérifiée |
| `test_total_premier_livre_sans_taxe` etc. | unitaire social | vrai `Book`, `CatalogueEnMemoire` réel, vrai calcul |
| `test_retrouve_le_prix_ajoute[sqlite]` | intégration | vrai SQLite |
| `test_emprunter_un_livre[fake]` | unitaire social | vrai `Book`, vrai `EmprunterUnLivre`, `LivreRepositoryEnMemoire` |
| `test_retrouve_le_livre_ajoute[sqlite]` | intégration | vrai SQLite, vraie correspondance ligne ↔ objet |
| `test_application_assemblee_calcule_un_prix` | intégration | racine de composition, vrai SQLite, vrai calcul |

Le test d'intégration d'assemblage :

```python
def test_application_assemblee_calcule_un_prix() -> None:
    calculateur = creer_calculateur()
    livres = [Book("T", "A", 2000, "111"), Book("T", "A", 2000, "222")]

    assert calculateur.total(livres) == Decimal("22.48")
```

Il vérifie que les pièces s'emboîtent. Il n'a pas besoin de couvrir toutes les règles : les tests unitaires s'en chargent.

### Proportions

La pyramide classique : beaucoup de tests unitaires, moins d'intégration, très peu de bout en bout.
Pour une application très orientée accès aux données, on parle aussi de « trophée » : plus d'intégration.
La proportion dépend de l'endroit où vivent les risques. Ici, la règle de calcul est le risque principal.

### Relire le test de mutation

On relance `mutmut run` sur le code refactoré, avec les tests de la PR #18 pour `Book` et `Library`.

| Étape | Mutants | Tués | Survivants | Sans test |
|-------|--------:|-----:|-----------:|----------:|
| `feat/prix-sqlite` (état global) | | | | mutmut échoue : `IntegrityError` |
| Après refactoring, 18 tests | 106 | 70 | 22 | 14 |
| Après tests de `Book` (PR #18) et tests ciblés, 26 tests | 106 | 93 | 13 | 0 |

Trois enseignements.

1. **Le refactoring rend le test de mutation possible.** Sans état global, la suite se répète.
2. **Les 14 mutants « sans test »** étaient dans `Book`, `Library` et `LibraryMember`. Les tests de la PR #18 les tuent.
3. **Les survivants de `tarif.py` pointent une règle non testée.** Ce diff survit :

   ```diff
   -        taxe = Decimal(0) if total == 0 else (1 / total).quantize(CENT, ROUND_HALF_UP)
   +        taxe = Decimal(0) if total == 0 else (1 / total).quantize(CENT, None)
   ```

   Avec `None`, `Decimal` utilise son arrondi par défaut (au pair). Aucun test ne tombait sur une égalité exacte.
   Le test qui le tue utilise un prix de 8 : `1 / 8 = 0,125`. `ROUND_HALF_UP` donne 0,13, l'arrondi au pair donne 0,12.

   ```python
   def test_total_arrondit_la_taxe_vers_le_haut_sur_une_egalite() -> None:
       calculateur = CalculateurDePrix(CatalogueBouchon("8"))

       assert calculateur.total([livre("a"), livre("b")]) == Decimal("16.13")
   ```

   C'est la règle d'arrondi décidée par l'humain à la boucle 1 du cours précédent. Les anciens tests ne la protégeaient pas.

Autre cas : `raise LivreInconnuError(isbn)` devenu `LivreInconnuError(None)` survivait, car le test ne vérifiait que le type.
Le test porte maintenant `match="999"`.

Les 13 survivants restants se répartissent entre mutants équivalents (8 dans `catalogue_sqlite.py` : SQL en minuscules ou en majuscules ;
2 dans `total_avec_remise` : `quantize` sur des montants multiples de 0,5)
et code d'assemblage (3 dans `composition.py` : valeur par défaut du chemin, un ISBN de démonstration), à examiner en exercice.

### Exercices

1. Classez chaque test de `tests/` dans le tableau solitaire, social ou intégration.
2. Parmi les 13 survivants de `tarif.py`, `composition.py` et `catalogue_sqlite.py`, trouvez deux mutants équivalents et deux mutants qu'un test tuerait.
3. Réécrivez un test social en test solitaire. Que gagne-t-on ? Que perd-on ?

## 12 - Architecture hexagonale et VSA

### Objectifs

- lire le refactoring comme une architecture hexagonale ;
- décrire une architecture en tranches verticales (VSA) ;
- choisir selon le contexte.

Code, branche `cours/bloc-8-repository-livres` (PR [#21](https://github.com/M1-ICE-2026-2027/bookai-python/pull/21)) : [`handler.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/vsa/emprunter/handler.py), [`test_vsa_emprunter.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/tests/test_vsa_emprunter.py), [`composition.py`](https://github.com/M1-ICE-2026-2027/bookai-python/blob/cours/bloc-8-repository-livres/src/bookai/composition.py).

### L'hexagone, déjà là

Le refactoring des blocs 7 à 10 a produit les éléments de l'architecture hexagonale (ports et adaptateurs).

| Élément hexagonal | Dans bookai |
|-------------------|-------------|
| Domaine | `Book`, `LibraryMember`, `CalculateurDePrix`, cas d'usage `EmprunterUnLivre` |
| Ports sortants | `Catalogue` (une question : le prix), `LivreRepository` (CRUD sur les `Book`), tous deux des `Protocol` |
| Adaptateurs sortants | `CatalogueSqlite`, `CatalogueEnMemoire`, `LivreRepositorySqlite`, `LivreRepositoryEnMemoire` |
| Racine de composition | le point d'entrée (`main`, démarrage du framework) ; dans bookai, il délègue à `composition.py` (à la main ou avec un conteneur) |
| Adaptateur entrant | à créer : une API HTTP ou une ligne de commande |

![Architecture hexagonale de bookai : le domaine et les ports dans l'hexagone, les adaptateurs à l'extérieur, toutes les dépendances du code vers l'intérieur, la racine de composition en bas](architecture-hexagonale.svg)

Le schéma se lit ainsi : les flèches pleines sont des imports. L'adaptateur entrant importe le cas d'usage, le domaine importe ses ports, et les adaptateurs sortants importent les ports qu'ils implémentent. Aucune flèche ne sort de l'hexagone. Les flèches orange pointillées sont des créations faites à l'exécution par la racine de composition.

Le Repository est le port sortant le plus courant d'une architecture hexagonale : il garde les objets du modèle sans que le domaine connaisse l'infrastructure de persistance.
`Catalogue` est un port plus étroit, qui répond à une question. Le même schéma s'applique aux deux : port dans le domaine, adaptateurs à l'extérieur,
choix de l'adaptateur dans la racine de composition.

Règle de dépendance : les flèches du code source vont toujours vers l'intérieur.
Le domaine n'importe ni `sqlite3`, ni un framework web. Vérifiable : `grep -r "import sqlite3" src/bookai/tarif.py` ne trouve rien.

Organisation de dossiers possible. Les branches gardent une organisation à plat : `catalogue.py` et `livre_repository.py` deviennent `ports/`,
`catalogue_sqlite.py`, `catalogue_memoire.py` et les deux fichiers `livre_repository_*.py` deviennent `adaptateurs/`, `tarif.py` rejoint `domaine/`.

```text
src/bookai/
  domaine/        Book, LibraryMember, tarif.py
  ports/          catalogue.py, livre_repository.py   (Protocol)
  adaptateurs/    catalogue_sqlite.py, catalogue_memoire.py,
                  livre_repository_sqlite.py, livre_repository_memoire.py, api.py
  composition.py
tests/
  domaine/        tests unitaires
  adaptateurs/    tests de contrat et d'intégration
```

Atelier : un adaptateur entrant. Ajoutez une API FastAPI `GET /membres/{id}/prix` qui appelle `CalculateurDePrix`.
Le domaine ne change pas. Seuls `adaptateurs/api.py` et `composition.py` évoluent.

### Vertical Slice Architecture (VSA)

L'architecture en couches (ou hexagonale) découpe par rôle technique : contrôleurs, services, accès aux données.
La VSA découpe par fonctionnalité : chaque tranche contient tout ce dont une fonctionnalité a besoin, de l'entrée jusqu'à l'infrastructure de persistance.

```text
src/bookai/
  emprunter/
    handler.py        la fonctionnalité « emprunter un livre »
    tests/
  facturer/
    handler.py        la fonctionnalité « calculer le prix »
    catalogue.py      le port, propre à cette tranche
    tests/
  consulter_catalogue/
    handler.py
    tests/
  partage/            ce qui est vraiment commun : Book, Decimal, erreurs
```

Principe : on minimise le couplage entre tranches et on maximise le couplage à l'intérieur d'une tranche.
Une modification de « facturer » reste dans le dossier `facturer/`.

#### L'accès aux données dans une tranche

Dans l'hexagone, les cas d'usage partagent des repositories : `EmprunterUnLivre` reçoit un `LivreRepository`,
qu'une autre fonctionnalité peut utiliser aussi.
Jimmy Bogard, qui a nommé la VSA ([article](https://www.jimmybogard.com/vertical-slice-architecture/)), refuse la règle rigide
« le contrôleur appelle un service, qui appelle un repository ». Il traite chaque requête comme un cas d'usage à part,
avec l'accès aux données qui lui convient. Le handler d'une tranche peut donc accéder directement à l'infrastructure de persistance (ici SQLite) :

```python
# emprunter/handler.py
def emprunter(connexion: sqlite3.Connection, isbn: str) -> Resultat[None, LivreAbsent]:
    ligne = connexion.execute(
        "SELECT disponible FROM fiche_livre WHERE isbn = ?", (isbn,)
    ).fetchone()
    if ligne is None:
        return Err(LivreAbsent(isbn))
    connexion.execute("UPDATE fiche_livre SET disponible = 0 WHERE isbn = ?", (isbn,))
    return Ok(None)
```

Aucun repository ne s'intercale entre le handler et l'infrastructure de persistance. La tranche connaît la table et ne lit que les colonnes dont elle a besoin.
Trois conséquences :

- le test de la tranche traverse le handler et une vraie base de données SQLite en mémoire ; il n'a pas besoin d'un fake ;
- un changement de schéma touche chaque tranche qui utilise la table ;
- deux tranches qui lisent la même table dupliquent du SQL.

Une tranche peut aussi garder un port, comme `facturer/catalogue.py` ci-dessus. Le choix se fait tranche par tranche.

### Comparaison

| Critère | Couches / hexagonale | VSA |
|---------|----------------------|-----|
| Découpage | par rôle technique | par fonctionnalité |
| Ajouter une fonctionnalité | touche plusieurs dossiers | ajoute un dossier |
| Règles métier partagées | naturelles dans le domaine | à placer dans `partage/`, avec discipline |
| Accès aux données | un repository par objet racine, partagé par les cas d'usage | chaque tranche choisit : requêtes directes dans son handler, ou son propre port |
| Remplacer une technologie (infrastructure de persistance, framework) | un adaptateur | à refaire tranche par tranche |
| Risque | abstractions sans contrat propre : fichiers de transit qui recopient une signature | duplication, dérive entre tranches |
| Convient à | domaine riche, règles partagées, longue durée | nombreuses fonctionnalités indépendantes, équipes en parallèle |

Les deux approches se combinent : une tranche peut avoir une structure hexagonale interne, avec son propre port.

### Pour bookai

- La règle de prix (taxe, arrondi, remise) est riche et partagée : un domaine hexagonal la protège bien.
- Les fonctionnalités « emprunter », « facturer », « consulter le catalogue » sont indépendantes : une VSA convient.
- Un choix raisonnable : tranches par fonctionnalité, domaine de tarification partagé et isolé dans `partage/`.

### Retour à l'exercice de revue de code

L'[exercice de revue](exercice-revue-de-code-architectures.md) compare six projets. Reprenez-le avec ce vocabulaire :
`spring-petclinic` (couches), le template FastAPI (couches plates), les projets RealWorld (par ressource, proches d'une VSA).
Pour chacun, dites où se trouvent le domaine, les ports et les adaptateurs, ou pourquoi ils n'existent pas.

### Exercices

1. Dessinez l'hexagone de bookai avec l'API ajoutée. Placez chaque fichier.
2. Découpez bookai en tranches VSA. Qu'y a-t-il dans `partage/` ? Pourquoi ?
3. Une nouvelle règle de remise fidélité arrive. Combien de fichiers modifie-t-on dans chaque organisation ?

## 13 - Métriques de qualité de code et tests d'architecture

### Objectifs

- lire les métriques usuelles (complexité, couplage, cohésion, distance à la séquence principale) comme des thermomètres ;
- écrire une règle d'architecture qui échoue en CI quand une dépendance interdite apparaît ;
- boucler : mesurer de nouveau, comme au bloc 1, mais sur le code et sur l'architecture.

### Une métrique est un thermomètre

Écrire du code pour faire baisser un chiffre produit du code étrange qui plaît au thermomètre.
On écrit le code le plus clair possible, puis on regarde ce que les chiffres en disent.
Les chiffres indiquent où regarder.

### Les métriques d'une classe ou d'une fonction

| Métrique | Ce qu'elle compte | Ce qu'elle raconte |
|----------|-------------------|--------------------|
| Tokens | le code efficace, sans commentaires ni mise en forme | le coût de lecture, pour un humain pressé ou un agent |
| Complexité cyclomatique (McCabe) | les chemins indépendants : chaque `if`, `for`, `while`, `and`, `or`, `except` en ajoute un | le nombre minimum de tests pour couvrir la fonction |
| WMC (Chidamber et Kemerer) | la somme des complexités des méthodes d'une classe | une *god class* quand il est élevé |
| Complexité cognitive (SonarSource) | la difficulté de compréhension, l'imbrication coûte cher | les pyramides d'indentation que la cyclomatique laisse passer |
| Fan-out, CBO | les autres types dont une classe dépend | ce qui casse quand un voisin change |
| Cohésion (TCC, LCOM) | la part des paires de méthodes qui partagent un attribut | à faible cohésion, une classe est deux classes collées (bloc 5) |

```python
def frais(poids, express):          # 1 chemin de base
    if poids > 20:                  # +1
        return 30
    if express and poids > 5:       # +1 pour le if, +1 pour le and
        return 15
    return 5                        # complexité = 4 : il faut 4 cas de test
```

Les mesures ne voient ni le nommage, ni le domaine, ni la qualité du découpage.
Dix petites classes font baisser le WMC de chacune et peuvent rendre l'ensemble illisible.

### Les métriques d'une couche (Robert C. Martin)

| Mesure | Définition |
|--------|------------|
| Ca, couplage afférent | les modules d'autres couches qui importent celle-ci : ils cassent quand elle change |
| Ce, couplage efférent | les modules de la couche qui importent une autre couche : elle casse quand l'autre change |
| I, instabilité | Ce / (Ca + Ce). À 0, tout le monde dépend de la couche. À 1, elle dépend de tout le monde |
| A, abstraction | la part de classes abstraites (`Protocol`, `ABC`) |
| D, distance | \|A + I − 1\|. À 0, la couche est sur la séquence principale |

Une couche stable doit être abstraite, une couche instable peut être concrète.
Le domaine d'une architecture hexagonale est stable et porte les ports : sa distance D est proche de 0.
Une couche stable et concrète est difficile à changer. Une couche instable et abstraite déclare des abstractions que personne n'utilise.

Le principe des dépendances stables (bloc 9) se vérifie avec I : si X dépend de Y et que I(Y) est supérieur à I(X), le lien est une violation.

Sur bookai, domaine, ports, adaptateurs et `main` ont chacun leur valeur de I et de A.
Le domaine se trouve près de I = 0, la racine de composition près de I = 1.

### Outils Python pour les métriques

| Outil | Rôle |
|-------|------|
| `radon` | complexité cyclomatique, indice de maintenabilité, métriques brutes |
| `xenon` | échoue en CI quand la complexité dépasse un seuil (s'appuie sur `radon`) |

Ca, Ce, I, A et D se calculent à partir du graphe d'imports. Aucun outil courant ne les affiche : un petit script suffit,
en comptant les imports entre couches et les `Protocol` de chaque couche.
Dépôt de référence, avec le détail des métriques et leur notation : [METRIQUES.md](https://github.com/guillaumeagile/omni-product-python/blob/main/docs/METRIQUES.md).

### Tests d'architecture

Java a ArchUnit, .NET a NDepend et ArchUnitNET. Python offre plusieurs bibliothèques plus petites, qui couvrent l'essentiel : les règles sur les imports entre modules.

| Bibliothèque | Approche | Usage |
|--------------|----------|-------|
| `import-linter` | contrats déclarés dans `pyproject.toml` ou `.importlinter` | commande `lint-imports` en CI |
| `pytest-archon` | règles écrites en Python, exécutées par pytest | un test par règle |
| `PyTestArch` | API proche d'ArchUnit, exécutée par pytest | un test par règle |
| `tach` | modules déclarés avec leurs dépendances autorisées | commande `tach check` en CI |
| `deptry` | dépendances du `pyproject.toml` : inutilisées, manquantes, transitives | contrôle des paquets, pas des modules |

Aucun outil Python ne reprend l'ensemble de NDepend (requêtes sur le code, tableau de bord de dette, graphe interactif).
Les métriques de couche se calculent avec le script ci-dessus, les règles se vérifient avec une des bibliothèques du tableau.

#### Exemple avec `import-linter`

Le domaine ne dépend de rien d'extérieur. Les adaptateurs dépendent du domaine, jamais l'inverse.

```ini
[importlinter]
root_package = bookai

[importlinter:contract:hexagone]
name = Le domaine ne connaît pas l'infrastructure
type = forbidden
source_modules = bookai.domaine
forbidden_modules =
    bookai.infrastructure
    sqlite3

[importlinter:contract:couches]
name = Couches de l'hexagone
type = layers
layers =
    bookai.main
    bookai.infrastructure
    bookai.application
    bookai.domaine
```

Le contrat `forbidden` empêche `domaine` d'importer `sqlite3`, directement ou par transitivité.
Le contrat `layers` autorise une couche à importer celles qui sont dessous, jamais celles qui sont dessus.
Dans la CI, `lint-imports` échoue et la PR reste rouge.

#### Exemple avec `pytest-archon`

```python
from pytest_archon import archrule

def test_le_domaine_ne_depend_pas_de_l_infrastructure():
    (
        archrule("le domaine est pur")
        .match("bookai.domaine*")
        .should_not_import("bookai.infrastructure*")
        .should_not_import("sqlite3")
        .check("bookai")
    )
```

La syntaxe exacte dépend de la version installée : consultez la documentation de la bibliothèque avant de copier l'exemple.

#### Ce qu'on verrouille

Les règles qui valent le coût d'être écrites pour bookai :

1. le domaine n'importe ni infrastructure, ni framework, ni `sqlite3` ;
2. les adaptateurs n'importent pas entre eux ;
3. seule la racine de composition connaît toutes les couches ;
4. en VSA, une tranche n'importe pas une autre tranche, seulement `partage/`.

### La boucle

Le bloc 1 mesurait la qualité des tests avec `mutmut`.
Le bloc 13 mesure la qualité du code avec des métriques et celle de l'architecture avec des tests d'architecture.
Ces trois mesures forment le tableau de bord d'une PR :

| Question | Outil |
|----------|-------|
| Les tests vérifient-ils quelque chose ? | test de mutation |
| Le code reste-t-il lisible et peu couplé ? | métriques |
| L'architecture tient-elle ? | tests d'architecture |

Après chaque refactoring (blocs 2 à 12), on mesure de nouveau. La roue repart du bloc 0 avec un dépôt dont on connaît l'état.

### Exercices

1. Calculez la complexité cyclomatique de `frais(poids, express)` à la main, puis avec `radon cc`. Écrivez les cas de test minimum.
2. Installez `import-linter` sur votre fork. Écrivez le contrat `forbidden` du domaine. Ajoutez `import sqlite3` dans le domaine et constatez l'échec.
3. Calculez I pour le domaine, l'infrastructure et `main`. Quelle flèche viole le principe des dépendances stables si le domaine importe l'infrastructure ?
4. Choisissez un autre outil du tableau (`pytest-archon`, `PyTestArch`, `tach`). Réécrivez le même contrat. Lequel préférez-vous, et pourquoi ?

## À retenir

1. Un test de mutation mesure ce que les assertions vérifient. La couverture de lignes ne le mesure pas.
2. Un test qui attend l'erreur d'un code faux fige un bogue.
3. Un état global (Singleton déguisé) rend les tests non répétables. mutmut l'a révélé.
4. Un smell est un indice. Le catalogue de smells dit quoi regarder, le catalogue de refactorings dit quel geste appliquer.
5. Une signature qui peut lever une exception sans le dire ment. Un cas attendu s'écrit dans le type de retour (union, `Maybe`, `Either`),
   un invariant cassé reste une exception, une erreur attrapée puis ignorée est à éviter.
6. `map`, `and_then`, `filter` et `reduce` enchaînent les étapes d'un traitement. La première erreur traverse les étapes suivantes sans les exécuter.
7. Un type précis règle plusieurs smells : la Primitive Obsession (`NewType`, objet-valeur), les états qui se contredisent (union), les listes exposées (`Sequence`, `tuple`).
   Un `match` sans cas par défaut garde la vérification d'exhaustivité.
8. La cohésion se lit dans deux tableaux : méthode / attribut, puis méthode / dépendances extérieures. Le premier seul peut faire paraître cohésive une classe qui ne l'est pas.
9. Les dépendances cachées sont les plus coûteuses : elles n'apparaissent pas dans les signatures.
10. L'injection de dépendances par le constructeur, une fabrique et une racine de composition suffisent pour commencer.
    Au-delà de quelques classes, la racine de composition accueille un conteneur d'injection (`dependency-injector`, `punq`, `injector`, `wireup`, `dishka`, `Depends` de FastAPI).
    Ce conteneur n'a aucun lien avec Docker. Il gère aussi la durée de vie des objets (singleton, scoped, transient). Le domaine l'ignore.
11. Une abstraction décrit le besoin du client. L'interface appartient au client.
    Une abstraction claire porte un contrat que toute implémentation respecte (LSP) : le type dit la signature, le test de contrat dit le comportement.
    Un test la justifie : une doublure dans un test solitaire, ou deux implémentations dans un test de contrat. Un collaborateur qui accepte un test social n'en a pas besoin.
    Pour les opérations CRUD sur les objets du modèle, l'abstraction a un nom : le Repository.
    Il parle le vocabulaire du domaine, rend des objets du domaine et cache l'infrastructure de persistance.
12. Le stub vérifie l'état, l'espion et le mock vérifient les interactions, le fake rend un comportement réaliste.
13. Un test de contrat garde le fake honnête.
14. Solitaire, social, intégration : chaque catégorie répond à un risque différent.
15. L'architecture hexagonale découle des blocs précédents. La VSA change l'axe de découpage.
16. Une métrique est un thermomètre : on écrit le code le plus clair, puis on lit les chiffres.
17. Une règle d'architecture s'écrit en test (`import-linter`, `pytest-archon`, `PyTestArch`, `tach`) et échoue en CI quand une dépendance interdite apparaît.

## Exercice final (hors séance)

Sur un fork de bookai-python, à partir de `feat/prix-sqlite` :

1. Appliquez le refactoring (`CalculateurDePrix`, `Catalogue`, `LivreRepository`, deux implémentations de chacun, racine de composition).
2. Ajoutez un adaptateur PostgreSQL et son test avec Testcontainers.
3. Ajoutez un adaptateur entrant (API ou ligne de commande).
4. Lancez `mutmut run`. Tuez au moins trois survivants. Justifiez les mutants équivalents.
5. Ouvrez une PR. La CI (lint, tests, mutation) doit être verte. Le commentaire de mutation doit apparaître.
   Le job `mutation` et le script `scripts/mutation_report.py` viennent de la PR #18 : reprenez-les dans votre fork.

Barème indicatif : conception (6), tests (6), mutation (4), lisibilité de la PR (4).

## Annexe - Démonstrations du bloc 1

### Démonstration 1 : des tests écrits par une IA (PR #18)

La PR [#18](https://github.com/M1-ICE-2026-2027/bookai-python/pull/18) ajoute 9 tests générés par un modèle économique.
Ils passent au vert. La CI a ajouté un job `mutation` qui commente la PR.

Résultat : 28 mutants, 24 tués, 4 survivants, soit 86 %.

Les 4 survivants sont tous dans `LibraryMember.calculator` de `master` :

```diff
-        total = total + 2 + (1 / total)
+        total = total + 2 - (1 / total)
```

Le seul test de `calculator` attend une `ZeroDivisionError`. `total` vaut 0 au premier tour, donc `1 / total`
plante avant que la formule compte. Changer `+` en `-`, `2` en `3` ou `1` en `2` ne change pas ce comportement.
**Le test fige un bogue.** Il passe tant que le code est faux et échouerait le jour où le code serait corrigé.

Questions à poser à la classe :

1. Quel test écririez-vous pour tuer ces 4 mutants ?
2. Ce test échoue sur le code actuel. Qu'en concluez-vous ?
3. Qui décide du résultat attendu ?

La réponse à la question 3 est l'humain. Le résultat attendu vient de la règle métier. Le code ne peut pas le fournir : il est l'objet du test.

### Démonstration 2 : mutmut refuse de tourner sur `feat/prix-sqlite`

Sur le code de départ, `pytest` passe (13 tests). `mutmut run` échoue :

```text
Failed to run clean test
sqlite3.IntegrityError: UNIQUE constraint failed: livre.isbn
```

mutmut exécute la suite plusieurs fois dans le même processus. Le test `test_prix_du_livre_returns_price_added_in_database`
insère l'ISBN `777`. Au deuxième passage, la connexion globale contient déjà `777`.

Le cours précédent avait contourné le problème : « les tests partagent la même connexion, d'où un ISBN dédié (`777`) ».
Le test de mutation montre que ce contournement masquait un défaut de conception : **un état global rend les tests non répétables**.

Les blocs 7 à 11 corrigent ce défaut. Au bloc 11, on relance mutmut.
