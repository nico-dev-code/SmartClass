# SmartClass – Better classrooms, better learning

## Présentation

SmartClass est un projet de supervision de l'environnement des salles de classe à l'aide d'un Raspberry Pi et d'un Sense HAT.

L'objectif est de mesurer plusieurs paramètres environnementaux afin d'évaluer le confort des étudiants pendant les cours.

Les données sont récupérées, enregistrées dans une base de données et affichées sur une interface web.

## Fonctionnalités

- Mesure de la température.
- Mesure de l'humidité.
- Mesure de la pression atmosphérique.
- Calcul d'un score de confort personnalisé.
- Affichage des données en temps réel sur un tableau de bord.
- Consultation de l'historique des mesures.
- Possibilité pour les étudiants de donner leur avis sur leur confort (trop chaud, confortable ou trop froid).
- Affichage de certaines informations directement sur la matrice LED du Sense HAT.
- Mode simulation permettant de tester le site sans Raspberry Pi.

## Technologies utilisées

- **Python** : logique principale du projet.
- **Flask** : serveur web et gestion des routes.
- **SQLite** : stockage des mesures et des retours utilisateurs.
- **HTML / CSS / JavaScript** : interface web.
- **Chart.js** : affichage des graphiques.
- **Raspberry Pi et Sense HAT** : récupération des données environnementales et affichage LED.

## Structure du projet

```text
SmartClass/
│
├── static/
│   ├── images/
│   ├── script.js
│   └── style.css
│
├── templates/
│   ├── about.html
│   ├── base.html
│   ├── feedback.html
│   ├── history.html
│   └── index.html
│
├── app.py
├── database.py
├── sensors.py
├── display.py
├── smartclass.db
├── requirements.txt
└── .gitignore
```

## Installation

### 1. Récupérer le projet

Télécharger ou copier le dossier SmartClass sur la machine.

### 2. Créer un environnement virtuel

Sur Windows :

```bash
python -m venv venv
```

Activer l'environnement :

```powershell
.\venv\Scripts\Activate.ps1
```

Sur Raspberry Pi :

```bash
python3 -m venv --system-site-packages venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

Sur Raspberry Pi, installer également le paquet Sense HAT si nécessaire :

```bash
sudo apt install sense-hat
```

## Lancement du projet

### Sur ordinateur (mode simulation)

Le projet peut être lancé sans Raspberry Pi grâce au mode simulation.

```bash
python app.py
```

Ouvrir ensuite le navigateur à l'adresse :

http://127.0.0.1:5000

### Sur Raspberry Pi (mode réel)

Lancer le serveur Flask en désactivant le mode simulation :

```bash
SIMULATION_MODE=false python app.py
```

Le serveur est alors accessible sur le réseau local à l'adresse :

```text
http://ADRESSE_IP_DU_RASPBERRY:5000
```

Pour connaître l'adresse IP du Raspberry Pi :

```bash
hostname -I
```

### Affichage sur le Sense HAT

Dans un second terminal, lancer :

```bash
python display.py
```

Le programme utilise les données fournies par le serveur Flask pour afficher les informations sur la matrice LED.

## API

Le projet propose plusieurs routes permettant de récupérer et d'envoyer des données :

| Route | Méthode | Description |
|---|---|---|
| `/api/sensors` | GET | Récupération des dernières mesures |
| `/api/history` | GET | Consultation de l'historique |
| `/api/feedback` | GET | Récupération des avis |
| `/api/feedback` | POST | Enregistrement d'un avis |

## Base de données

Les données sont enregistrées dans une base SQLite (`smartclass.db`).

Les mesures sont automatiquement enregistrées par le serveur à intervalles réguliers.

Les avis des étudiants sont également conservés afin de pouvoir consulter les retours sur le confort de la salle.

## Remarques

- Le mode simulation permet de développer et tester l'application sans matériel.
- Le mode réel nécessite un Raspberry Pi équipé d'un Sense HAT.
- Le score de confort est un indicateur personnalisé du projet et ne constitue pas une mesure scientifique.
- Le Sense HAT ne mesure pas directement la concentration de CO₂ ni la qualité de l'air.

## Projet étudiant

SmartClass est réalisé dans le cadre d'un projet informatique autour de l'amélioration du confort dans les salles de classe.

**Better classrooms, better learning.**