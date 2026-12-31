# Travaux pratiques de commande industrielle

[English](en.md) · [Français](fr.md) · [Nederlands](nl.md) · [Tiếng Việt](vi.md)

## Historique du cours

Kim Phuc Tran a rédigé le premier manuscrit en **2012** et a enseigné ce cours en **2013**. De **2014 à 2018**, il a révisé et complété les supports de cours. En **2026**, il a actualisé les exemples et les références, révisé le texte anglais et publié cette édition. Elle comprend une nouvelle présentation des équipements connectés et des exercices sur l’IA industrielle. Ce dépôt contient les travaux pratiques en Python qui accompagnent le manuel.

[Lire le manuel en anglais](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Télécharger le PDF](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Guide illustré en anglais](../textbook/COURSE.md)

Depuis la racine du dépôt, lancer `python -m device_labs all --out results`. Ouvrir les CSV et `results/summary.json`. Un tableur français doit utiliser la virgule comme séparateur de champs et le point comme séparateur décimal. Pour chaque expérience, rendre un extrait annoté, une prédiction, le résultat de la variante et une limite de l'essai. Les seuils et délais sont propres à cette simulation.

## 1. Étalonner une voie de pesage

Le transmetteur 0–20 kg délivre nominalement 4–20 mA. À partir de cinq masses étalons, ajuster le courant en fonction de la masse, puis inverser la droite pour calculer la masse indiquée. Dans `calibration.csv`, les quatre masses de vérification (2, 7, 13 et 18 kg) sont distinctes des masses d'étalonnage. Calculer sur ces quatre lignes le maximum de l'erreur absolue avant et après correction. On obtient respectivement 0,1375 et 0,01011 kg pour une limite fixée à 0,05 kg.

```sh
python -m device_labs calibration --span-shift-pct 1 --out results/drift
```

La sensibilité varie de 1 % après l'étalonnage. L'erreur maximale corrigée atteint 0,16989 kg. Identifier la masse qui fixe ce maximum. Expliquer pourquoi réexaminer les cinq valeurs qui ont servi à l'ajustement ne révèle pas cette dérive. Quelles mesures supplémentaires faudrait-il pour étudier une hystérésis ?

## 2. Suivre un vérin cycle par cycle

Une électrovanne alimentée commande la sortie d'un vérin à rappel par ressort. Chaque ligne de `sequence.csv` contient les entrées lues au début du cycle, puis l'état et la commande calculés. À la mise sous tension, l'automate simulé est en HOLD. Avec des entrées valides et le vérin rentré, un front de réarmement donne STOPPED, puis un front de marche distinct donne READY. Deux fins de course simultanément actifs, une trame invalide ou la perte de l'autorisation de fonctionnement entraînent HOLD.

```sh
python -m device_labs sequence --scenario nominal --out results/nominal
python -m device_labs sequence --scenario jam --out results/jam
```

En fonctionnement nominal, une pièce déclenche la sortie à 40 ms. Le fin de course sorti est lu à 60 ms, le fin de course rentré à 90 ms. Avec un vérin bloqué, le retour de position attendu manque au terme de 80 ms. Relever le premier cycle qui coupe la commande. Dans l'essai par défaut, une trame périmée arrive à 110 ms. Expliquer l'absence de redémarrage à 120 ms et le retour à READY à 180 ms.

## 3. Observer la saturation d'un variateur

Le moteur simulé atteint 240 tr/min à pleine commande. Sa constante de temps vaut 0,60 s. Les deux correcteurs PI sont échantillonnés à 0,05 s. La consigne passe de 140 à 320 tr/min à 2 s, puis à 120 tr/min à 5 s. L'intégration conditionnelle suspend l'accumulation lorsque celle-ci aggraverait la saturation. Dans `speed.csv`, comparer le terme intégral et le rapport de commande des deux correcteurs à 5 s.

Sur les sept secondes qui suivent la baisse de consigne, l'intégrale numérique de l'erreur absolue vaut 26,81 (tr/min)·s avec intégration conditionnelle et 301,64 avec le PI ordinaire. Le temps nécessaire pour rester dans la bande ±3 tr/min jusqu'à la fin de l'essai vaut respectivement 1,45 et 3,20 s. Pour recalculer ces valeurs, utiliser les vitesses de fin de pas.

```sh
python -m device_labs speed --high-rpm 180 --out results/reachable
```

Les deux correcteurs atteignent désormais un temps de stabilisation de 1,20 s. Relier ce résultat au temps passé en saturation. Quelles données électriques manquent pour déduire le courant réel du moteur ?

## 4. Distinguer une anomalie de courant d'une donnée inutilisable

Un modèle fournit un courant de référence à partir de la masse et de la vitesse. Les 20 premiers échantillons sains fixent le seuil à la plus grande valeur absolue du résidu plus 0,06 A, soit 0,09499 A. Les 70 arrivées suivantes servent à l'évaluation. Un décalage de 0,50 A est injecté entre 50 et 69 s inclus. Deux échantillons admissibles consécutifs doivent dépasser le seuil pour déclencher l'alarme d'état. Une trame périmée, horodatée dans le futur ou signalée invalide remet le compteur à zéro.

Dans `monitor.csv`, suivre la première alarme à 51 s, les trames périmées à 54 et 55 s et la reprise à 56 s. Le système peut évaluer 64/70 arrivées. Il signale 14/17 échantillons de défaut admissibles et 0/47 échantillons sains admissibles. Les six autres génèrent une alarme de qualité. Expliquer pourquoi ce résultat, obtenu sur un défaut unique, ne mesure pas un taux de détection par événement en usine.

```sh
python -m device_labs monitor --age-limit-s 5 --out results/age5
```

La couverture passe à 67/70. Identifier les trois exclusions restantes et justifier le choix d'un délai acceptable à partir de la dynamique du procédé.

## 5. Recette d'une cellule de tri

Dans `capstone.csv`, la bascule, le variateur et le vérin fonctionnent ensemble avec un pas de 10 ms. La consigne vaut 140 tr/min. Une masse indiquée supérieure à 12 kg déclenche une demande de déviation si la vitesse est à ±3 tr/min de la consigne à l'arrivée. Les pièces pèsent 8, 14, 16 et 17,5 kg. Le scénario nominal termine trois cycles de déviation.

Pendant la déviation de la troisième pièce, une trame de position âgée de 40 ms arrive à 4210 ms pour une limite de 30 ms. La commande de sortie tombe dans le même cycle. Le retour des trames fraîches laisse la machine en HOLD, puis viennent le réarmement à 4500 ms et la marche à 4600 ms. Deux déviations se terminent. Consigner le devenir de la pièce interrompue comme indéterminé.

```sh
python -m device_labs capstone --fault-age-ms 30 --out results/boundary
```

À la limite exacte de 30 ms, le scénario de défaut échoue à démontrer le déclenchement attendu. Le scénario nominal reste accepté. Produire une fiche de recette avec l'exigence, l'instant observé, le signal et le verdict. Proposer une mesure indépendante du passage en sortie. Barème sur 10 : étalonnage et unités (2), chronologie (2), dynamique du variateur (2), dénominateurs des alarmes (2), traçabilité de la recette (2).

## De l’automate à la maintenance prédictive

Le [complément au chapitre 10](../extension/EDGE.md) s’inspire des travaux de thèse de Le Hoang Nguyen. Un seuil réglé sur deux convoyeurs convient-il à un troisième ? Comparez ce seuil à celui que vous calibrez sur la machine cible. Comptez les déclenchements intempestifs par heure de fonctionnement normal avec données valides. Expliquez les contributions du courant et des vibrations à 1 252 s. Repérez la défaillance passée inaperçue sur la machine 0.

Le [second exercice](../extension/EDGE.md#6-when-should-the-detector-adapt) s’appuie sur les travaux de thèse de Viet Hieu Tran. Pourquoi le système ne déclenche-t-il aucune alarme à 1,910 A à la seconde 1 140, alors qu’il en déclenche une à 1,810 A à la seconde 1 252 ? Comparez les charges et les vibrations. Que faut-il vérifier avant de mettre à jour le modèle de référence ?

```sh
python -m extension.edge_conveyors
python -m extension.edge_conveyors --target 0
```

Les fichiers CSV contiennent des données simulées. Utilisez les [mesures des trois bancs d’essai](https://doi.org/10.57745/OHCU8G) de Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey et Kim Phuc Tran pour le travail de recherche distinct.

## Atlas des dispositifs et exercices d’IA industrielle

L’édition anglaise comprend 13 chapitres, quatre annexes et 31 figures. Choisir deux instruments dans l’[inventaire des 35 familles](../atlas/devices.csv) et préciser une vérification indépendante pour chacun. Exécuter `python atlas/replay.py` pour retrouver les décisions sur le filtre, puis `python extension/industrial_ai.py --out results/industrial_ai` pour comparer les erreurs sur les rouleaux dans chaque atelier. [Rejeu du filtre](../atlas/replay.py) · [Exercice textile](../extension/INDUSTRIAL_AI.md) · [Étude des trois convoyeurs](../extension/EDGE.md)

[Rechercher dans l’atlas hors ligne](../atlas/index.html)

[Préhension guidée par caméra : étalonnage, déplacement et fermeture de la pince](../extension/VISION_PICK.md)

## Programmer un automate en Python et en C++

À 70 ms, le colis pèse exactement 1 kg, mais la mesure est marquée invalide. Prévoyez la décision, puis rejouez les quatorze cycles. Repérez la lecture de l’image des entrées dans le programme Python pour Revolution Pi et la commande des deux voyants dans le programme C++ pour Arduino Opta.

[Programmer un automate en Python et en C++](../extension/plc_programming/README.md)
