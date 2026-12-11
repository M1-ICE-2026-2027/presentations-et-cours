# Cours détaillé

Dec 3, 2026 · @Guillaume

## Fil rouge : du patron à l'architecture

Un patron de conception et un style d'architecture résolvent le même problème à deux échelles : la plupart des patrons du GoF se retrouvent, agrandis, dans l'architecture d'un système. Le cours s'appuie sur cette idée. Chaque chapitre sur un patron se termine par un encart « Et à l'échelle de l'architecture ? », et le chapitre 8 reprend le tableau ci-dessous pour montrer qu'une architecture moderne est un assemblage de patrons connus.

| Patron | À l'échelle de la classe | À l'échelle de l'architecture | Chapitres |
| --- | --- | --- | --- |
| Fabrique, injection de dépendances | Construire un objet sans connaître sa classe concrète | Racine de composition (composition root) du monolithe | 3, 8, 11 |
| Singleton | Une seule instance par processus | Durée de vie gérée par le conteneur d'injection (singleton, scoped, transient) | 3 |
| Stratégie | Interface avec plusieurs implémentations interchangeables | Port de l'architecture hexagonale : le domaine dépend d'une interface, l'infrastructure fournit l'implémentation | 5, 8 |
| Adaptateur | Convertir une interface en une autre | Adaptateur de l'hexagonale, couche anti-corruption face à un système legacy | 4, 8 |
| Façade | Une classe qui masque un sous-système | API publique d'un module du monolithe modulaire | 4, 8 |
| Proxy | Substitut local d'un objet | Cache, passerelle d'API, client d'un service distant | 4, 6 |
| Décorateur, chaîne de responsabilités | Envelopper un objet pour ajouter un comportement | Middleware et pipeline de traitement (validation, journalisation, transaction) | 4, 5 |
| Commande | Encapsuler une demande dans un objet | Commande CQRS, message envoyé sur un bus | 5, 8 |
| Médiateur | Centraliser les échanges entre objets | Bus de commandes et de requêtes | 5, 8 |
| Observateur, publication/souscription | Notifier des abonnés d'un changement | Événement de domaine, événement d'intégration entre modules ou services | 5, 6 |
| Mémento | Sauvegarder et restaurer l'état d'un objet | Instantané et reconstruction par event sourcing | 5, 8 |
| État | Comportement qui dépend d'un état interne | Cycle de vie d'une commande, saga comme machine à états | 5, 6 |
| Itérateur | Parcourir sans exposer la structure | Flux asynchrones, pagination, streaming | 5 |

Un deuxième fil court sur tout le cours : une application de gestion de commandes (panier, paiement, expédition). Elle démarre comme un monolithe en couches, dans l'esprit J2EE, et évolue à chaque chapitre : patrons dans les chapitres 3 à 6, tests au chapitre 7, découpage en modules et architecture hexagonale au chapitre 8, conteneurs au chapitre 10. Le chapitre 11 en fait le projet final.

Numérotation : le plan de l'onglet précédent a deux chapitres 7 (testabilité et architectures modernes). Cet onglet les numérote 7 et 8, et décale la suite d'un rang (clean code 9, cloud-ready 10, mise en oeuvre 11).

## Enchaînement des parties

1. Définitions et présentation : on nomme le problème. Un patron est un compromis documenté, et il existe à deux échelles.
2. Création, structuration, comportement : on parcourt le catalogue en suivant la vie d'un objet (comment il est construit, assemblé, comment il coopère).
3. Communication : les mêmes coopérations traversent un réseau, et les patrons changent de nature.
4. Testabilité : le critère qui départage les conceptions, et la raison pratique de tout découpler.
5. Architectures modernes : ce découplage appliqué à l'échelle d'un système, avec les patrons précédents comme briques.
6. Clean code et clean testing : faire évoluer le code qui compose ces architectures sans le casser.
7. Cloud-ready : exécuter et configurer le tout ailleurs que sur le poste du développeur.
8. Mise en œuvre : assembler le tout dans un projet et justifier chaque choix.

## 1 et 2 - Définitions et présentation

Les étudiants repartent avec une idée claire : un patron est un vocabulaire partagé et un compromis documenté, pas du code à recopier.

**Objectifs**

- Définir un patron par sa forme : nom, problème, contexte, solution, conséquences.
- Situer les patrons par rapport à l'architecture (couches, MVC, monolithe modulaire) et présenter le tableau du fil rouge.
- Savoir quand ne pas utiliser un patron.

**Contenu**

- Origine : Alexander en architecture de bâtiment, puis le GoF en 1994. Les trois familles : création, structuration, comportement.
- Méthodologie : partir du besoin technique, identifier les classes types du patron, décrire leurs collaborations.
- Limites : certains patrons comblent un manque du langage. En Java, C# ou TypeScript modernes, une stratégie est souvent une fonction, un itérateur est un flux, un singleton est une durée de vie confiée au conteneur d'injection.
- Rappels d'architecture : couches, MVC, et ce qui a remplacé les frameworks d'entreprise J2EE (monolithe modulaire, frameworks légers). Aperçu de l'hexagonale, développée au chapitre 8.
- Choisir un patron : décrire d'abord la force qui pousse au changement, puis comparer les conséquences. Le surcoût de complexité est un critère à part entière.

**Atelier (en binôme)**

Lire un extrait de code J2EE ancien distribué par l'enseignant. Repérer les patrons déjà présents sans être nommés (façade, singleton, fabrique) et ceux qui manquent. Présenter ensuite l'application de commandes du fil rouge.

**Pour enchaîner**

Le problème est nommé. Les trois chapitres suivants suivent la vie d'un objet : sa construction, son assemblage, sa coopération avec les autres.

## 3 - Patrons de création

Le fil conducteur du chapitre : un objet ne doit pas décider seul de la façon dont ses collaborateurs sont construits. L'injection de dépendances en est l'aboutissement.

**Objectifs**

- Comprendre le pouvoir des types et des abstractions : dépendre d'une interface plutôt que d'une classe concrète.
- Savoir écrire et reconnaître fabrique abstraite, constructeur, prototype et singleton.
- Passer de la fabrique écrite à la main à l'injection de dépendances.

**Contenu**

- Fabrique abstraite et constructeur : quand `new` dans le code métier devient un obstacle (test, changement d'implémentation).
- Prototype : copie d'objets, immutabilité et copie défensive.
- Singleton, à discuter : pourquoi il rend le code difficile à tester (état global caché), et ce qui le remplace (durée de vie singleton gérée par le conteneur).
- Injection de dépendances : par constructeur, par propriété ou par méthode, avec une préférence argumentée pour le constructeur. Racine de composition. Conteneur ou injection manuelle.

**Atelier**

Dans l'application de commandes, un service de paiement instancie directement son client HTTP. Les étudiants extraient une interface, injectent la dépendance par le constructeur, puis écrivent un test avec une implémentation factice.

**Et à l'échelle de l'architecture ?**

La racine de composition d'un monolithe modulaire est la fabrique abstraite du système : c'est le seul endroit qui connaît toutes les implémentations concrètes.

**Pour enchaîner**

Un objet sait maintenant se faire donner ses collaborateurs. Reste à décider comment ces objets s'assemblent : c'est la structuration.

## 4 - Patrons de structuration

Ce chapitre apprend à composer des objets plutôt qu'à en hériter, et prépare le terrain du monolithe modulaire : une frontière bien dessinée est un patron de structuration.

**Objectifs**

- Préférer la composition à l'héritage et expliquer pourquoi (couplage, fragilité de la classe de base).
- Savoir écrire adaptateur, pont, composite, décorateur, façade et proxy, et les distinguer : tous enveloppent un objet, mais pour des raisons différentes.
- Découvrir les types union (somme) comme alternative moderne à une hiérarchie de classes ouverte.

**Contenu**

- Adaptateur : brancher un composant dont l'interface ne convient pas (bibliothèque tierce, API legacy).
- Pont : séparer une abstraction de son implémentation pour les faire évoluer indépendamment.
- Composite : traiter un objet seul et un groupe de la même façon (arbre de catégories, règles de remise combinées).
- Types union : modéliser un ensemble fermé de cas, avec vérification d'exhaustivité par le compilateur.
- Décorateur : ajouter un comportement (journalisation, cache) sans modifier la classe.
- Façade : une seule porte d'entrée vers un sous-système.
- Proxy : un substitut qui contrôle l'accès (chargement différé, droits, appel distant).

**Atelier**

Le module de paiement du fil rouge doit appeler un fournisseur tiers dont l'API ne correspond pas à l'interface du domaine. Les étudiants écrivent l'adaptateur, puis un décorateur qui journalise et réessaie les appels échoués.

**Et à l'échelle de l'architecture ?**

L'adaptateur devient l'adaptateur de l'architecture hexagonale ou une couche anti-corruption face à un système legacy. La façade devient l'API publique d'un module : tout ce qui n'y figure pas reste interne. Le proxy, enfin, est le client d'un service distant ou une passerelle d'API.

**Pour enchaîner**

Les objets sont assemblés. Il faut maintenant décrire comment ils coopèrent et font varier leur comportement.

## 5 - Patrons de comportement

Ce chapitre est le plus dense : il traite des coopérations évolutives entre objets, et c'est celui où les patrons se transforment le plus en briques d'architecture. Les patrons rares (interpréteur, visiteur) sont survolés, le temps gagné va à l'itérateur et aux Results.

**Objectifs**

- Choisir entre stratégie, état, commande et observateur selon la force en jeu.
- Reconnaître les patrons derrière des outils quotidiens : middleware (chaîne de responsabilités), bus de commandes (médiateur), événements (observateur).
- Modéliser une erreur de façon explicite avec un Result plutôt qu'avec des exceptions.

**Contenu**

- Chaîne de responsabilités : une requête traverse des maillons qui la traitent ou la passent.
- Commande : encapsuler une demande, la mettre en file, l'annuler, la rejouer.
- Médiateur : centraliser les échanges. Un bus de commandes et de requêtes en est une mise en œuvre courante ; CQRS reste un principe d'architecture (chapitre 8).
- Observateur : notifier des abonnés. Mémento : sauvegarder un état pour le restaurer.
- Stratégie, état et patron de méthode : trois façons de faire varier un comportement. Montrer l'exemple qui les distingue.
- Itérateur en détail : un itérateur paresseux, la différence avec une liste, les flux asynchrones.
- Results et validation : un type qui porte succès ou échec, chaînage des étapes, accumulation des erreurs de validation (principe de la programmation ferroviaire).
- Interpréteur et visiteur : survol, avec le cas où le visiteur reste utile (parcours d'un arbre de syntaxe) et celui où le filtrage par motifs le remplace.

**Atelier**

Le tunnel de validation d'une commande : vérifier le panier, le stock, l'adresse. Les étudiants l'écrivent d'abord comme une chaîne de responsabilités, puis comme une suite de fonctions retournant un Result, et comparent la lisibilité des deux.

**Et à l'échelle de l'architecture ?**

La chaîne de responsabilités est le middleware d'une application web. La commande et le médiateur forment le cœur de CQRS. L'observateur devient l'événement de domaine, le mémento devient l'instantané d'un système en event sourcing.

**Pour enchaîner**

Ces coopérations restent dans un seul processus. Quand elles traversent un réseau, les mêmes patrons changent de nature.

## 6 - Communication et systèmes distribués

Quand deux composants ne partagent plus la même mémoire, les patrons de comportement changent de nature : un appel de méthode devient un message qui peut se perdre, arriver deux fois ou arriver dans le désordre.

**Objectifs**

- Distinguer appel synchrone et message asynchrone, et en mesurer les conséquences (couplage temporel, disponibilité, cohérence).
- Utiliser publication/souscription et file de messages pour découpler des composants.
- Connaître les parades aux pannes : outbox transactionnel, idempotence, saga.

**Contenu**

- Publication/souscription : un éditeur ne connaît pas ses abonnés. Différence entre événement (un fait passé) et commande (une demande).
- File de messages : lissage de charge, livraison au moins une fois, conséquences pour le code qui consomme.
- Outbox transactionnel : écrire en base et publier un message de façon atomique, sans transaction distribuée.
- Idempotence : traiter deux fois le même message ne doit rien changer.
- Saga : enchaîner des étapes distribuées avec des actions de compensation, vue comme une machine à états.
- Proxy distant : le client d'un service qui cache le réseau, et ce qu'il ne peut pas cacher (latence, panne).

**Atelier**

Le module de commandes publie « commande validée » et le module d'expédition l'écoute. Les étudiants simulent un message reçu deux fois et écrivent le test qui prouve que l'expédition reste correcte.

**Et à l'échelle de l'architecture ?**

Ce chapitre est déjà à l'échelle de l'architecture. Il fait la transition vers le chapitre 8 : un événement publié entre deux modules d'un même monolithe est le premier pas vers un découpage en services.

**Pour enchaîner**

Avant d'assembler des architectures entières, on vérifie qu'on sait tester ce qu'on construit : la testabilité est le critère qui départage les conceptions.

## 7 - Testabilité

La testabilité est le critère qui relie tout le reste : un code qu'on ne peut pas tester sans mock est presque toujours un code mal découplé. Les patrons des chapitres 3 à 6 sont réutilisés ici comme outils de test.

**Objectifs**

- Distinguer test unitaire solitaire (une classe, dépendances remplacées) et test sociable (un comportement, avec ses collaborateurs réels).
- Repérer ce qui empêche de tester (new dans le métier, état global, horloge, réseau) et le corriger par découplage.
- Tester sans mock quand c'est possible, et utiliser des conteneurs pour les tests d'intégration.

**Contenu**

- Test unitaire et test sociable : ce qu'on teste (un comportement, pas une méthode), pourquoi un test lié à l'implémentation gêne le refactoring.
- Découplage : ports et adaptateurs en miniature, extraction d'interface, injection de l'horloge et du générateur d'identifiants.
- Tester sans mock : doublures écrites à la main (fake en mémoire, stub), modèle découplé des entrées-sorties, fonctions pures. Quand un mock reste justifié (vérifier un effet de bord sortant).
- Tests d'intégration avec conteneurs : base de données ou broker réels lancés dans Docker pendant le test (Testcontainers), isolation entre tests, temps d'exécution.

**Atelier**

Le service de commandes utilise l'horloge système, un singleton de configuration et un dépôt en base. Les étudiants le rendent testable en trois étapes : injecter l'horloge, remplacer le dépôt par un fake en mémoire, puis écrire un test d'intégration du vrai dépôt sur une base éphémère.

**Et à l'échelle de l'architecture ?**

L'architecture hexagonale est une stratégie de testabilité : le domaine se teste sans infrastructure, les adaptateurs se testent avec des conteneurs. Ce lien est repris au chapitre 8.

**Pour enchaîner**

On sait découpler et tester. Une architecture moderne est ce découplage appliqué à l'échelle d'un système.

## 8 - Architectures modernes

C'est le chapitre pivot : chaque style d'architecture est présenté comme un assemblage de patrons déjà vus, en reprenant le tableau du fil rouge.

**Objectifs**

- Expliquer pourquoi le monolithe modulaire a remplacé les frameworks d'entreprise J2EE, et quand passer à des services séparés.
- Dessiner une architecture hexagonale et une organisation en tranches verticales, et dire laquelle choisir.
- Comprendre CQRS et event sourcing, et surtout leur coût.

**Contenu**

- Monolithe modulaire : des modules aux frontières strictes (façade publique, données privées), communiquant par appel de façade ou par événements. Comment vérifier les frontières par un test d'architecture.
- Architecture hexagonale : le domaine au centre, des ports (stratégie) et des adaptateurs. Sens des dépendances, inversion de contrôle.
- Vertical Slice Architecture : organiser le code par fonctionnalité plutôt que par couche technique. Complémentarité avec l'hexagonale, et risque de duplication.
- CQRS : séparer les modèles de lecture et d'écriture. Commande + médiateur côté écriture, requêtes dédiées côté lecture. CQRS ne suppose ni event sourcing ni bus de messages.
- Event sourcing : l'état est la somme des événements passés (mémento et observateur à l'échelle du système). Avantages (historique, audit), coûts (évolution des événements, complexité des lectures).
- Systèmes interdépendants : asynchronisme, bus de messages, cohérence éventuelle. Reprise des notions du chapitre 6.

**Atelier**

Partir de l'application de commandes en couches et la découper en trois modules (catalogue, commandes, expédition). Les étudiants définissent la façade de chaque module, écrivent un test d'architecture qui interdit les accès directs entre modules, et décident ce qui passe par un événement.

**Pour chaque style, la question à poser**

Quel patron voyez-vous dedans, et quel problème résout-il ? Un style dont on ne sait pas nommer les patrons est un style dont on ne maîtrise pas les conséquences.

**Pour enchaîner**

On dispose d'architectures. Avant de les livrer, on s'assure de savoir faire évoluer le code qui les compose sans tout casser.

## 9 - Clean code et clean testing

Ce chapitre consolide les réflexes de refactoring avant la mise en œuvre : on ne choisit pas un patron pour décorer le code, on y arrive en refactorant un code qui souffre.

**Objectifs**

- Reconnaître les odeurs de code qui appellent un patron (conditions en cascade, classe qui fait tout, duplication).
- Refactorer par petits pas, sous la protection de tests.
- Écrire des tests lisibles, qui servent de documentation.

**Contenu**

- Odeurs de code et refactorings associés : extraire une méthode, extraire une interface, remplacer une condition par du polymorphisme (stratégie ou état).
- Principes SOLID relus à travers les patrons : responsabilité unique, ouvert/fermé (stratégie, décorateur), inversion des dépendances (injection, ports).
- Pyramide de tests : la place des tests unitaires, d'intégration et de bout en bout, et le coût de maintenance de chaque niveau.
- TDD : le cycle rouge, vert, refactor comme moyen de faire émerger les patrons. Les tests d'architecture comme garde-fou.
- Clean testing : un test, un comportement ; nommage ; données de test construites avec un constructeur ; pas de logique dans les tests.

**Atelier**

Les étudiants reçoivent une classe qui fait trop de choses. Sans modifier son comportement, ils écrivent d'abord des tests de caractérisation, puis extraient une interface, isolent la responsabilité qui varie derrière une stratégie, et comparent avec la solution de l'enseignant.

**Et à l'échelle de l'architecture ?**

Le même mouvement existe à grande échelle : on découpe un monolithe en modules par refactoring progressif, sous la protection de tests d'architecture et de tests d'intégration.

**Pour enchaîner**

Reste à faire tourner le tout ailleurs que sur le poste du développeur.

## 10 - Cloud-ready

Une application cloud-ready se démarre n'importe où, sans modification, et se configure de l'extérieur. Ce chapitre montre que ces propriétés viennent encore des patrons : injection de la configuration, adaptateurs vers l'infrastructure, proxys vers les services.

**Objectifs**

- Conteneuriser l'application de commandes et la lancer avec sa base de données.
- Exposer une API RESTful propre et la faire évoluer sans casser ses clients.
- Externaliser la configuration et les secrets.

**Contenu**

- Docker : image, couches, fichier de construction à étapes, composition de plusieurs conteneurs en local.
- API RESTful : ressources, verbes, codes de statut, versionnement, contrat décrit par une spécification (OpenAPI). L'API est la façade du module.
- Configuration externalisée : variables d'environnement, séparation code et configuration, secrets hors du dépôt.
- Applications sans état, sondes de santé, journaux sur la sortie standard : ce que demande une plateforme d'exécution.
- Étude de cas : faire évoluer un ancien projet J2EE vers un monolithe modulaire dans un conteneur. Quelles étapes, dans quel ordre, avec quels tests.

**Atelier**

Les étudiants conteneurisent le monolithe modulaire du chapitre 8, remplacent la base en dur par une variable d'environnement et vérifient que le test d'intégration du chapitre 7 passe dans le conteneur.

**Et à l'échelle de l'architecture ?**

Le port de l'hexagonale fait que le passage d'une base locale à un service géré du cloud ne touche que l'adaptateur. C'est la meilleure démonstration que l'architecture se prépare avec des patrons simples.

**Pour enchaîner**

Tout est en place pour l'assemblage final, où chaque patron et chaque frontière doit être justifié.

## 11 - Mise en œuvre

Les étudiants assemblent tout ce qui précède dans un petit projet, en équipe de deux, sur l'application de commandes. Le critère de réussite n'est pas le nombre de fonctionnalités, mais la justification de chaque choix de patron ou d'architecture.

**Objectifs**

- Modéliser les patrons choisis dans un diagramme de classes UML qui reste lisible.
- Livrer une application modulaire, testée, qui démarre dans un conteneur.
- Pratiquer l'inversion de contrôle et l'injection de dépendances jusqu'à la racine de composition.

**Déroulé**

- Modélisation UML. Un diagramme de classes par module, où chaque patron est annoté de son rôle (par exemple « stratégie : calcul des frais de port »), plus un diagramme de composants montrant les frontières.
- Réalisation en binôme. Une fonctionnalité imposée (appliquer un code promotionnel à une commande, puis notifier l'expédition), à écrire en TDD dans la tranche verticale du module concerné.
- Revue croisée entre binômes. Chaque équipe explique un patron utilisé, un patron écarté et pourquoi.

**Grille d'évaluation indicative**

| Critère | Ce qu'on regarde |
| --- | --- |
| Choix des patrons | Justifiés par un problème réel, pas par habitude |
| Frontières des modules | Façade respectée, test d'architecture présent |
| Tests | Un comportement par test, peu de mocks, un test d'intégration |
| Injection de dépendances | Aucune création d'objet collaborateur dans le métier |
| Conteneur | L'application démarre avec une commande |

Ce chapitre peut se réduire à la modélisation UML et à une démonstration de l'enseignant.
