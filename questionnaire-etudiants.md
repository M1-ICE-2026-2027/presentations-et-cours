# Questionnaire de début de module

**Module :** UE 702a, Conception avancée (design patterns, principes SOLID) et Développement orienté test et refactoring (test unitaire, mock)
**Formation :** Master MIASHS, parcours ICE-LD (Ingénierie continue pour les écosystèmes logiciels et données), Université Toulouse - Jean Jaurès

Ce questionnaire sert à mieux connaître votre parcours, ce que vous savez déjà et ce que vous attendez du module. Il n'est pas noté. Répondez le plus honnêtement possible : une réponse « je ne sais pas » est une information utile.

Les réponses sont utilisées uniquement pour préparer le module. Ne mettez pas de données sensibles (santé, situation familiale, opinions).

---

## 1. Identité

- Nom et prénom : AFRAKLA Alae Ddine
- Adresse e-mail (université) : alae-ddine.afrakla@etu.univ-tlse2.fr
- Année : [*] M1 &nbsp;&nbsp; [ ] M2
- Groupe de TD (si connu) :

présent au cours de du 11 décembre 

## 2. Parcours

- Diplôme d'entrée (licence, BUT, école, autre) et année d'obtention : Licence Informatique, obtenue en 2026 à l'Université Toulouse Jean Jaurès.
- Parcours précédent en informatique (formation, stages, alternance) : Licence MIASHS, parcours Informatique. Réalisation de plusieurs projets universitaires et personnels en programmation, développement web, bases de données et tests logiciels.
- Avez-vous déjà travaillé en entreprise dans le développement logiciel ? [*] Oui &nbsp;&nbsp; [ ] Non
  - Si oui, durée et type de poste : Stage de deux mois en développement C#/.NET MVC, avec utilisation de SQL Server et traitement d'anomalies liées à la gestion des inventaires.
- Entreprise d'alternance ou de stage actuelle (secteur et taille, si vous le souhaitez) : Actuellement à la recherche d'une alternance.
- Rythme d'alternance : 3 semaines à l'université, 6 semaines en entreprise. Ce rythme pose-t-il une contrainte particulière pour le suivi du module ? : 
## 3. Langages et outils

1. **Niveau par domaine.** Indiquez votre niveau dans chaque domaine : **0** = jamais utilisé, **1** = notions, **2** = pratique régulière, **3** = à l'aise, je peux enseigner.

   | Domaine                                     | Niveau (0-3) | Commentaire |
   | ------------------------------------------- | ------------ | ----------- |
   | Programmation orientée objet                | 2            | Pratiquée principalement en Java.    |
   | Java                                        | 2            | Projets universitaires et personnels. |
   | C# / .NET                                   | 1            | Utilisé pendant mon stage. |
   | TypeScript / JavaScript                     | 1            | Utilisé dans des projets web. |
   | Python                                      | 1            | Développement backend et traitement de données. |
   | Tests unitaires                             | 2            | Utilisation de JUnit et pytest. |
   | TDD (développement piloté par les tests)    | 1            | Quelques notions. |
   | Git et travail en équipe                    | 2            | Utilisation de Git et GitLab. |
   | Docker / conteneurs                         | 1            | En cours d'apprentissage. |
   | API REST / HTTP                             | 2            | Création et utilisation d'API REST. |
   | UML et modélisation                         | 2            | Pratiquée pendant ma licence. |
   | Bases de données relationnelles             | 2            | SQL, PostgreSQL, SQLite et SQL Server. |
   | Messagerie (RabbitMQ, Kafka, ou équivalent)  | 0            | Jamais utilisé. |
   | Cloud (AWS, Azure, GCP, ou équivalent)       | 1            | Quelques notions de déploiement. |

2. **Autres langages ou outils.** Ajoutez ceux que vous utilisez.

   | Langage ou outil | Niveau (0-3) | Commentaire |
   | ---------------- | ------------ | ----------- |
   | React / Next.js  | 1            | Développement d'applications web. |
   | Flask            | 1            | Développement backend. |
   | MongoDB          | 1            | Travaux pratiques universitaires. |
   | HTML / CSS       | 2            | Création d'interfaces web. |

   

## 4. Patrons et architectures

1. **Connaissances.** Indiquez ce que vous connaissez déjà, même vaguement.

   | Notion                                                                     | Connue ? (Oui / Un peu / Non) | Où l'avez-vous rencontrée ? |
   | -------------------------------------------------------------------------- | ----------------------------- | --------------------------- |
   | Patrons de conception (GoF) : fabrique, singleton, observateur, stratégie… | Un peu                        | Cours de programmation orientée objet. |
   | Injection de dépendances / inversion de contrôle                           | Un peu                        | Développement avec .NET. |
   | Architecture en couches, MVC                                               | Oui                           | Stage et projets de développement. |
   | Monolithe modulaire                                                        | Un peu                        | Projets personnels. |
   | Architecture hexagonale (ports et adaptateurs)                             | Un peu                        | Recherches personnelles. |
   | Vertical Slice Architecture                                                | Non                           | |
   | CQRS                                                                       | Non                           | |
   | Event sourcing                                                             | Non                           | |
   | Architectures événementielles, bus de messages                             | Non                           | |
   | Principes SOLID                                                            | Un peu                        | Programmation orientée objet. |
   | Clean code                                                                 | Un peu                        | Projets personnels et universitaires. |
   | Pyramide de tests, tests d'architecture                                    | Un peu                        | Projets avec des tests unitaires, d'intégration et de bout en bout. |

## 5. Ce que vous avez déjà mis en pratique

Écrivez vos réponses sous chaque « Réponse : ». Vous pouvez continuer sur plusieurs lignes, en les indentant de 4 espaces.

- Décrivez en quelques lignes un projet, un code ou une architecture que vous avez conçu ou fait évoluer.
  - Réponse :

    J'ai travaillé sur un projet personnel appelé Garden Schools, une application web de gestion scolaire qui permet de gérer les élèves, les notes, les absences, les bulletins scolaires, les emplois du temps et certaines opérations administratives et comptables.

    Le projet repose sur une séparation entre le frontend, le backend et la base de données. J'ai également travaillé sur l'authentification, les droits d'accès, les tests automatisés et le déploiement de l'application avec l'aide d'outils d'intelligence artificielle.

- Langage :
  - Réponse :

    Python avec Flask pour le backend, JavaScript avec React pour le frontend et SQL avec PostgreSQL pour la base de données.

- Taille approximative (lignes de code, nombre de classes, nombre d'utilisateurs) :
  - Réponse :

    L'application comporte plusieurs modules fonctionnels, environ 480 tests backend et 91 tests de bout en bout. Je n'ai pas mesuré précisément le nombre de lignes de code ni le nombre de classes.

- Ce qui vous a posé problème :
  - Réponse :

    La principale difficulté a été de garder une architecture cohérente au fur et à mesure de l'ajout de nouvelles fonctionnalités. J'ai également rencontré des problèmes liés à l'intégrité des données, aux droits d'accès et aux régressions provoquées par certaines modifications. Cela m'a permis de comprendre l'importance des tests et d'une bonne conception dès le début d'un projet.

## 6. Usage de l'IA

Cochez les cases avec un `x` (`[x]`). Écrivez vos réponses sous chaque « Réponse : », sur plusieurs lignes si besoin, en les indentant de 4 espaces.

- Utilisez-vous des outils d'IA générative (ChatGPT, Claude, Copilot, Cursor, etc.) dans la vie courante ?
  - [ ] Jamais
  - [ ] Parfois
  - [*] Souvent
  - [ ] Tous les jours

- Et pour vos études (rédaction, compréhension de cours, révisions) ? Lesquels et pour quoi faire :
  - Réponse :

    J'utilise principalement ChatGPT pour mieux comprendre mes cours, obtenir des explications et des exemples supplémentaires, préparer mes révisions et m'aider lorsque je rencontre des difficultés dans mes travaux pratiques. Je l'utilise également pour améliorer la rédaction.

- Dans le développement logiciel, que faites-vous avec l'IA ?
  - [ ] Compléter du code
  - [*] Générer des fonctions ou des classes
  - [*] Écrire des tests
  - [ ] Refactorer
  - [*] Expliquer du code existant
  - [*] Déboguer
  - [ ] Utiliser un agent de codage autonome
  - [ ] Rien de tout cela

- Votre entreprise d'alternance encadre-t-elle l'usage de l'IA (outils autorisés, interdits, règles de confidentialité) ?
  - Réponse :

    Je suis actuellement à la recherche d'une alternance.

- Comment vérifiez-vous le code produit par une IA avant de l'utiliser ?
  - Réponse :

    J'essaie de comprendre le code généré et je vérifie son fonctionnement en l'exécutant. J'utilise également des tests unitaires et des tests d'intégration e. Je vérifie que les modifications n'introduisent pas de régressions dans les fonctionnalités existantes.

    Je ne me fie pas uniquement aux réponses de l'IA et je préfère m'appuyer sur des résultats concrets.

- Un exemple où l'IA vous a fait gagner du temps :
  - Réponse :

    Dans mes projets personnels, l'IA m'a permis de gagner beaucoup de temps dans la recherche et la correction d'erreurs, la génération de tests automatisés et la mise en place de certaines fonctionnalités. Elle m'aide également à identifier des cas limites auxquels je n'aurais pas forcément pensé seul.

- Un exemple où l'IA vous a fait perdre du temps ou vous a induit en erreur :
  - Réponse :

    Il m'est arrivé que l'IA corrige un problème tout en introduisant de nouvelles erreurs dans d'autres parties de l'application. Elle peut également affirmer qu'une fonctionnalité fonctionne alors que les résultats des tests montrent le contraire. J'ai donc parfois dû reprendre certaines parties du code et effectuer plusieurs vérifications avant de trouver la véritable origine du problème.

- Selon vous, comment l'IA va-t-elle changer les métiers du logiciel (développeur, architecte, testeur, data) d'ici 5 ans ?
  - Réponse :

    Je pense que l'IA va automatiser une grande partie des tâches répétitives, notamment la génération de code, la documentation et certains tests. Les développeurs passeront probablement davantage de temps à comprendre les besoins, concevoir les applications et vérifier la qualité du code produit.

    Je pense également que les métiers vont évoluer vers une collaboration de plus en plus importante avec les outils d'IA, sans pour autant supprimer le besoin de compétences techniques et humaines.

- Quelles compétences deviennent plus importantes, lesquelles moins ?
  - Réponse :

    Selon moi, la conception logicielle, l'architecture, la sécurité, les tests, la compréhension des besoins et l'esprit critique deviennent plus importants.

    Certaines tâches répétitives, comme l'écriture manuelle de code standard ou la mémorisation de certaines syntaxes, pourraient devenir moins importantes. Cependant, les fondamentaux de la programmation restent indispensables pour comprendre, vérifier et corriger le code généré par l'IA.

- Souhaitez-vous que le module intègre l'IA (par exemple l'utiliser pour générer des tests ou refactorer, puis critiquer le résultat) ?
  - [ * ] Oui
  - [ ] Non
  - [ ] Sans avis

## 7. Attentes

- Qu'attendez-vous de ce module ? (trois points au maximum)
  - Attente 1 : Comprendre les patrons de conception et savoir choisir le bon patron en fonction d'un problème concret.
  - Attente 2 : Apprendre à concevoir des applications bien structurées, maintenables et évolutives en appliquant les principes SOLID.
  - Attente 3 : Approfondir mes connaissances en tests unitaires, TDD, mocks et refactoring.

- Quelle utilisation professionnelle prévoyez-vous des patrons et architectures vus en cours ?
  - Réponse :

    Je souhaite travailler dans le développement logiciel, principalement dans le développement backend et les applications métier. J'aimerais utiliser ces connaissances pour concevoir des applications fiables, faciliter leur maintenance et éviter les régressions lors de l'ajout de nouvelles fonctionnalités.

- Un sujet que vous voudriez absolument voir traiter :
  - Réponse :

    J'aimerais apprendre à améliorer l'architecture d'une application existante en appliquant progressivement les principes SOLID, les patrons de conception et le refactoring, tout en utilisant les tests pour vérifier que les modifications ne cassent pas les fonctionnalités existantes.

- Un sujet que vous voudriez éviter :
  - Réponse :

    Aucun sujet en particulier. Je préfère cependant que les notions théoriques soient accompagnées d'exemples pratiques et concrets.

- Préférez-vous des exercices plutôt :
  - [ ] en binôme
  - [ ] seul
  - [*] indifférent

## 8. Pour finir

- Une question que vous vous posez sur le sujet :
  - Réponse :

    Comment savoir quel patron de conception ou quelle architecture choisir pour un projet sans rendre inutilement le code plus complexe ?

- Autre chose que l'enseignant doit savoir sur votre situation pour bien vous accompagner ?
  - Réponse :

    Je réalise régulièrement des projets personnels en parallèle de mes études et j'utilise l'intelligence artificielle pour m'accompagner dans les partie les plus complex du développement. Je souhaite approfondir mes connaissances techniques pour être davantage autonome, mieux comprendre le code produit et être capable de prendre mes propres décisions en matière de conception et d'architecture.

---

Merci. Vos réponses permettront d'ajuster le rythme et les exemples du module.
