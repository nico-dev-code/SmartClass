Sur cle : 
 - pas venv 
 - pas smartclass.db
 - pas .git
 - pas _pychase_


cd ~/SmartClass

sudo apt update

sudo apt install python3-venv sense-hat

python3 -m venv --system-site-packages venv

source venv/bin/activate

pip install -r requirements.txt

SIMULATION_MODE=false python app.py



Accéder au site : 
hostname -I

puis http://adresse:5000


Ouvrir le site :
    Depuis Raspberry Pi:
        - http://localhost:5000


Test : 
SIMULATION_MODE=false python sensors.py



Terminal 1 :
SIMULATION_MODE=false python app.py

Terminal 2 : 
python display.py


Temperature -> Orange
Humidité -> Bleu
Pression -> Violet
Score de confort -> Vert
Votes -> Jaune 
Erreur connexion -> Rouge