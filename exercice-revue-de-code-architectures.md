# Exercice : revue de code sur des projets d'architectures variables

## Objectif

Lire du code que vous n'avez pas écrit, dans plusieurs langages et plusieurs époques, et en tirer une analyse d'architecture argumentée.

À la fin de l'exercice, vous savez :

- retrouver la structure d'un projet inconnu en moins de 30 minutes ;
- nommer le style d'architecture que vous observez et le justifier par des fichiers précis ;
- comparer deux approches d'une même fonction (exposer une API, accéder aux données, valider, configurer) ;
- formuler une remarque de revue de code utile : factuelle, localisée, avec une proposition.

## Format

- Durée : 3 heures en séance, plus un rendu à la maison.
- Travail en binôme.
- Chaque binôme étudie **un projet imposé** et **un projet de son choix** dans une autre famille (voir le tableau).
- Aucune exécution n'est obligatoire. Lire le code suffit. Lancer l'application est un plus.

## Les projets

| # | Famille | Projet | Ce qu'il montre | Point d'attention |
| --- | --- | --- | --- | --- |
| 1 | Java, J2EE | [javaee/javaee7-samples](https://github.com/javaee/javaee7-samples) | Les technologies Java EE 7 une par une : `servlet`, `ejb`, `jsf`, `jpa`, `jms`, `jta`, `jaxrs`, `cdi`, `batch`, `websocket` | Dernier push en 2017. Il faut un serveur d'applications pour exécuter les exemples |
| 2 | Java, Spring Boot | [spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic) | Application de référence Spring : contrôleurs, Spring Data JPA, Thymeleaf, validation, tests | Java 17 ou plus. Les anciennes diapositives du README décrivent une version antérieure à Spring Boot |
| 3 | Python, FastAPI | [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) | API FastAPI, front React, PostgreSQL, Docker Compose. Dossier `backend/app` : `api/routes`, `models.py`, `crud.py`, `deps.py` | Projet actif et populaire. Seul exemple de la liste avec un front dans le même dépôt |
| 4 | Python, Flask | [gothinkster/flask-realworld-example-app](https://github.com/gothinkster/flask-realworld-example-app) | API JSON Flask de type « Conduit » | Archivé depuis 2022 |
| 5 | TypeScript, Express | [gothinkster/node-express-realworld-example-app](https://github.com/gothinkster/node-express-realworld-example-app) | Express et Prisma, organisé par ressource : `article`, `auth`, `profile`, `tag` | Pas de front. Dernier push en mai 2024 |
| 6 | TypeScript, NestJS | [lujakob/nestjs-realworld-example-app](https://github.com/lujakob/nestjs-realworld-example-app) | NestJS et TypeORM ou Prisma, modules `article`, `user`, `profile`, `tag` | Pas de front. Dernier push en mars 2024 |

Les projets 4, 5 et 6 implémentent la même spécification, [RealWorld « Conduit »](https://github.com/gothinkster/realworld). Leurs différences viennent du langage et du framework, ce qui les rend comparables entre eux.

Le projet 1 se compare au projet 2 : même plateforme Java, deux époques.

## Déroulé

### Phase 1 : cartographie (45 minutes)

Pour chaque projet, répondez sans exécuter le code.

1. Quels sont les dossiers de premier niveau et le rôle de chacun ?
2. Où entre une requête HTTP ? Citez le fichier et la ligne.
3. Suivez une requête de la route jusqu'à la base de données. Listez chaque fichier traversé.
4. Où sont les règles métier ? Dans un seul endroit ou réparties ?
5. Où est la configuration (base de données, secrets, ports) ?
6. Où sont les tests ? Que couvrent-ils ?

Livrable : un schéma à la main ou en Mermaid, avec le chemin d'une requête annoté de noms de fichiers.

### Phase 2 : nommer l'architecture (30 minutes)

Pour chaque projet, choisissez le ou les termes qui conviennent et justifiez chaque choix par un fichier ou un dossier précis :

- N-tiers (présentation, service, accès aux données) ;
- MVC ;
- découpage par ressource ou par module ;
- tout dans un seul fichier ou presque ;
- autre (précisez).

Si le projet ne correspond à aucun terme, décrivez ce que vous voyez avec vos mots. Une description honnête vaut mieux qu'une étiquette mal ajustée.

### Phase 3 : revue de code (60 minutes)

Choisissez **cinq fichiers** par projet et rédigez au moins **trois remarques** de revue par projet, dont une positive.

Une bonne remarque contient :

- l'emplacement (fichier et ligne) ;
- l'observation, en une phrase ;
- l'impact (lisibilité, test, évolution, sécurité, performance) ;
- une proposition concrète.

Exemple de format :

```text
fichier : backend/app/crud.py:42
observation : la fonction mélange la lecture en base et la règle de calcul.
impact : le calcul ne se teste pas sans base de données.
proposition : extraire le calcul dans une fonction pure et l'appeler depuis crud.py.
```

### Phase 4 : comparaison (30 minutes)

Remplissez le tableau suivant pour vos deux projets, puis ajoutez deux lignes de votre choix.

| Critère | Projet A | Projet B |
| --- | --- | --- |
| Nombre de fichiers à ouvrir pour suivre une requête | | |
| Où vit la validation des entrées | | |
| Où vit l'accès aux données | | |
| Comment les dépendances sont assemblées | | |
| Facilité à écrire un test unitaire sur une règle métier | | |
| Effort pour ajouter un nouveau champ à une ressource (liste des fichiers modifiés) | | |
| | | |
| | | |

## Grille de lecture

Utilisez ces questions pendant toute la revue.

**Structure**
- Le nom d'un dossier décrit-il sa responsabilité ?
- Une couche appelle-t-elle une couche qui n'est pas juste en dessous ?
- Les objets de transport (réponses d'API) sont-ils distincts des objets de persistance ?

**Données**
- Où commence et où finit une transaction ?
- Les requêtes sont-elles construites à la main ou par un outil ?

**Erreurs et validation**
- Qui valide l'entrée : le framework, un schéma, du code maison ?
- Comment une erreur arrive-t-elle jusqu'au client ?

**Sécurité**
- Où est l'authentification ? Où est l'autorisation ?
- Comment les secrets sont-ils fournis ?

**Tests**
- Quels tests s'exécutent sans base de données ?
- Un test échoue-t-il pour une seule raison ?

## Rendu

Un fichier Markdown par binôme, déposé dans un fork de ce dépôt. Il contient :

1. les deux projets étudiés et la raison du second choix ;
2. les deux schémas de la phase 1 ;
3. les justifications de la phase 2 ;
4. les remarques de la phase 3 ;
5. le tableau de la phase 4 ;
6. un paragraphe de conclusion : quel projet vous seriez le plus à l'aise à faire évoluer, et pourquoi.

## Critères d'évaluation

| Critère | Points |
| --- | --- |
| Cartographie exacte, appuyée sur des fichiers réels | 5 |
| Architecture nommée et justifiée | 4 |
| Qualité des remarques de revue (précises, localisées, avec proposition) | 5 |
| Comparaison pertinente | 4 |
| Clarté et honnêteté de la conclusion | 2 |

## Conseils

- Lisez le point d'entrée en premier : `main.py`, `main.ts`, la classe annotée `@SpringBootApplication`, le descripteur de déploiement.
- Cherchez les noms de routes (`@GetMapping`, `@router.get`, `router.get(`, `@Get(`) pour retrouver les points d'entrée HTTP.
- Ouvrez les tests avant le code : ils montrent l'usage prévu.
- Citez ce que vous avez lu. Une affirmation sur un fichier que vous n'avez pas ouvert vaut zéro.
- Signalez l'âge du code. Un projet de 2017 reflète les pratiques de 2017.
