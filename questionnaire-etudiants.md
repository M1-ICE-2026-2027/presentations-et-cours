# Questionnaire de début de module

**Module :** UE 702a, Conception avancée (design patterns, principes SOLID) et Développement orienté test et refactoring (test unitaire, mock)
**Formation :** Master MIASHS, parcours ICE-LD (Ingénierie continue pour les écosystèmes logiciels et données), Université Toulouse - Jean Jaurès

Ce questionnaire sert à mieux connaître votre parcours, ce que vous savez déjà et ce que vous attendez du module. Il n'est pas noté. Répondez le plus honnêtement possible : une réponse « je ne sais pas » est une information utile.

Les réponses sont utilisées uniquement pour préparer le module. Ne mettez pas de données sensibles (santé, situation familiale, opinions).

---

## 1. Identité

- Nom et prénom : Maniriho Moïse
- Adresse e-mail (université) : moise.maniriho@etu.univ-tlse2.fr
- Année : [ ] M1 &nbsp;&nbsp; [ ] M2
- Groupe de TD (si connu) :

présent au cours de du 11 décembre  à 14h-18h  

## 2. Parcours

- Diplôme d'entrée (licence, BUT, école, autre) et année d'obtention :
- Parcours précédent en informatique (formation, stages, alternance) :
- Avez-vous déjà travaillé en entreprise dans le développement logiciel ? [ ] Oui &nbsp;&nbsp; [ ] Non
  - Si oui, durée et type de poste :
- Entreprise d'alternance ou de stage actuelle (secteur et taille, si vous le souhaitez) :
- Rythme d'alternance : 3 semaines à l'université, 6 semaines en entreprise. Ce rythme pose-t-il une contrainte particulière pour le suivi du module ? :

## 3. Langages et outils

1. **Niveau par domaine.** Indiquez votre niveau dans chaque domaine : **0** = jamais utilisé, **1** = notions, **2** = pratique régulière, **3** = à l'aise, je peux enseigner.

   | Domaine                                     | Niveau (0-3) | Commentaire |
   | ------------------------------------------- | ------------ | ----------- |
   | Programmation orientée objet                |    2         |POO en Java   |
   | Java                                        |    2          MathLib (Maven, TDD, CI)|
   | C# / .NET                                   |              |             |
   | TypeScript / JavaScript                     |   3          |             |
   | Python                                      |   2           |             |
   | Tests unitaires                             |   2            |pytest, JUnit|
   | TDD (développement piloté par les tests)    |              |             |
   | Git et travail en équipe                    |   3           |branches, pull requests, binôme, CI|
   | Docker / conteneurs                         |   2           |             |
   | API REST / HTTP                             |   2           |cours d'architecture REST|
   | UML et modélisation                         |   3          |             |
   | Bases de données relationnelles             |    3          |             |
   | Messagerie (RabbitMQ, Kafka, ou équivalent) |              |             |
   | Cloud (AWS, Azure, GCP, ou équivalent)      |              |             |

2. **Autres langages ou outils.** Ajoutez ceux que vous utilisez.

   | Langage ou outil | Niveau (0-3) | Commentaire |
   | ---------------- | ------------ | ----------- |
   |                  |              |             |
   |                  |              |             |
   |                  |              |             |

## 4. Patrons et architectures

1. **Connaissances.** Indiquez ce que vous connaissez déjà, même vaguement.

   | Notion                                                                     | Connue ? (Oui / Un peu / Non) | Où l'avez-vous rencontrée ? |
   | -------------------------------------------------------------------------- | ----------------------------- | --------------------------- |
   | Patrons de conception (GoF) : fabrique, singleton, observateur, stratégie… |          oui                  |                             |
   | Injection de dépendances / inversion de contrôle                           |                               |                             |
   | Architecture en couches, MVC                                               |          oui                  |                             |
   | Monolithe modulaire                                                        |                               |                             |
   | Architecture hexagonale (ports et adaptateurs)                             |          oui                  |                             |
   | Vertical Slice Architecture                                                |                               |                             |
   | CQRS                                                                       |                               |                             |
   | Event sourcing                                                             |           un peu              |                             |
   | Architectures événementielles, bus de messages                             |           un peu              |                             |
   | Principes SOLID                                                            |                               |                             |
   | Clean code                                                                 |                               |⟨TP qualité de code / lint⟩   |
   | Pyramide de tests, tests d'architecture                                    |            oui                |                            |

## 5. Ce que vous avez déjà mis en pratique

Écrivez vos réponses sous chaque « Réponse : ». Vous pouvez continuer sur plusieurs lignes, en les indentant de 4 espaces.

- Décrivez en quelques lignes un projet, un code ou une architecture que vous avez conçu ou fait évoluer.
  - Réponse :Proposition (à partir de MathLib — remplace par Plaida ou un autre si tu préfères) : « Bibliothèque mathématique en Java/Maven développée en binôme, avec une démarche TDD et une chaîne d'intégration continue (GitLab CI / Jenkins) qui rejoue tests et build à chaque push.
- Langage : 
  - Réponse :  Java (Maven) ⟨+ Python si tu cites le TP bookai⟩
- Taille approximative (lignes de code, nombre de classes, nombre d'utilisateurs) :
  - Réponse :
- Ce qui vous a posé problème :
  - Réponse : configuration de la CI, mise en place des tests

## 6. Usage de l'IA

Cochez les cases avec un `x` (`[x]`). Écrivez vos réponses sous chaque « Réponse : », sur plusieurs lignes si besoin, en les indentant de 4 espaces.

- Utilisez-vous des outils d'IA générative (ChatGPT, Claude, Copilot, Cursor, etc.) dans la vie courante ?
  - [ ] Jamais
  - [ ] Parfois
  - [ oui] Souvent
  - [ ] Tous les jours
- Et pour vos études (rédaction, compréhension de cours, révisions) ? Lesquels et pour quoi faire :
  - Réponse : Claude / ChatGPT pour comprendre des cours, réviser, générer puis critiquer du code et des tests, et m'aider à rédiger.
- Dans le développement logiciel, que faites-vous avec l'IA ?
  - [ defois] Compléter du code
  - [ ] Générer des fonctions ou des classes
  - [ ] Écrire des tests
  - [ ] Refactorer
  - [yes ] Expliquer du code existant
  - [ ] Déboguer
  - [ ] Utiliser un agent de codage autonome
  - [ ] Rien de tout cela
- Votre entreprise d'alternance encadre-t-elle l'usage de l'IA (outils autorisés, interdits, règles de confidentialité) ?
  - Réponse : autorisé
- Comment vérifiez-vous le code produit par une IA avant de l'utiliser ?
  - Réponse : Relecture du code, exécution des tests, lint et vérification de types (ruff, pyright, pytest), contrôle de la qualité des données de test, comparaison avec la doc/spec avant d'intégrer.
- Un exemple où l'IA vous a fait gagner du temps :
  - Réponse : Génération de tests unitaires, d'une regex de validation d'e-mail et de code répétitif sur un projet Python — gros gain sur les tâches fastidieuses.
- Un exemple où l'IA vous a fait perdre du temps ou vous a induit en erreur :
  - Réponse : Sur un exercice, l'assistant a halluciné les données d'un test : il a utilisé un titre de livre comme nom d'auteur dans searchBookByTitle (constructeur Book à trop de paramètres String) — le test "passait" mais testait la mauvaise chose. Autre cas : il n'a proposé qu'une validation ISBN-13 en oubliant l'ISBN-10
- Selon vous, comment l'IA va-t-elle changer les métiers du logiciel (développeur, architecte, testeur, data) d'ici 5 ans ?
  - Réponse : L'IA devient un assistant permanent qui absorbe le code répétitif et déplace l'effort vers la spécification, la relecture critique, la conception et les tests. Le développeur se rapproche d'un rôle de réviseur/pilote de code généré ; architecte et testeur gardent la main sur les choix structurants et la qualité, que l'IA ne garantit pas. Les métiers ne disparaissent pas, mais demandent plus de recul.
- Quelles compétences deviennent plus importantes, lesquelles moins ?
  - Réponse :spécifier un besoin, lire et critiquer du code, concevoir une architecture, écrire de bons tests, juger la qualité des données. Moins : mémoriser la syntaxe et écrire du boilerplate à la main
- Souhaitez-vous que le module intègre l'IA (par exemple l'utiliser pour générer des tests ou refactorer, puis critiquer le résultat) ?
  - [yes ] Oui
  - [ ] Non
  - [ ] Sans avis

## 7. Attentes

- Qu'attendez-vous de ce module ? (trois points au maximum)
  - Attente 1 : Comprendre et savoir appliquer les principes SOLID et les design patterns.
  - Attente 2 : Progresser en TDD, refactoring et tests (y compris les mocks).
  - Attente 3 : Savoir utiliser l'IA pour générer/refactorer, puis critiquer et sécuriser le résultat.
- Quelle utilisation professionnelle prévoyez-vous des patrons et architectures vus en cours ?
  - Réponse : Concevoir du code plus maintenable et testable sur mes projets (alternance et projets perso)
- Un sujet que vous voudriez absolument voir traiter :
  - Réponse :architecture hexagonale, mocking, ou tests d'architecture
- Un sujet que vous voudriez éviter :
  - Réponse :
- Préférez-vous des exercices plutôt :
  - [ ] en binôme
  - [ ] seul
  - [ ] indifférent

## 8. Pour finir

- Une question que vous vous posez sur le sujet :
  - Réponse :Comment articuler design patterns / SOLID avec un usage quotidien de l'IA sans accumuler de dette technique?
- Autre chose que l'enseignant doit savoir sur votre situation pour bien vous accompagner ?
  - Réponse :

---

Merci. Vos réponses permettront d'ajuster le rythme et les exemples du module.
