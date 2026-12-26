# Comparer les rencontres de campagne

Base de comparaison sur `develop` au commit `ca0bdf3f432a42c5b9178f7be59975611203e597`. Le 26 décembre 2026, capacité `game-balance-tooling` vérifiée sur Agent Toolkit 0.11.1 au commit `523e0e49f1f8b31658f267d4bbf9733318e4a02c`. Contrôle local facultatif avec Git et un clone privé autorisé. Aucun accès privé requis dans la CI publique.

## Reproduire depuis la racine

```powershell
$env:AGENT_TOOLKIT_DIR = 'D:\chemin\agent-toolkit'
python -B -m tools.campaign_balance
python -B -m unittest discover -s tests -v
python -B -m tools.session_toolkit --toolkit $env:AGENT_TOOLKIT_DIR --history exemple.json
```

Python 3.11+, bibliothèque standard pour les deux rapports. Exécuter avec `-m` pour permettre l’import de `src`. Le premier rapport présente la campagne statique. Pour comparer des observations, produire un fichier local synthétique, par exemple `{"campaign_balance_history":[{"stage":1,"route":"safe","ai_difficulty":"easy","result":"victory"}]}`. Comparer la liste à `local_play_observations` du témoin lancé avec `--save exemple.json`. Le contrôle lit les objets Git épinglés en mémoire et compare lui-même la liste complète. Une divergence interrompt la commande. Aucun chemin recherché automatiquement.

## Recette et limites

Windows, Python 3.11.1. 58 tests avant, 61 réussis avec accès et 60 réussis plus une comparaison ignorée sans accès. Les 54 groupes issus de 81 rencontres synthétiques concordent exactement, y compris les intervalles de Wilson. Aucun historique personnel lu. Les abandons et sept exemples de lignes inexploitables au total sont ignorés. Historique vide accepté, historique de type objet rejeté. Une ligne synthétique passée par la CLI confirme le format.

Le diagnostic statique, les 36 parties de référence (`python -m tools.autoplay_balance`) et `tests/smoke_pygame.py` avec SDL dummy, Pygame 2.6.1, sauvegarde temporaire et racine sur PYTHONPATH ont aussi réussi. Aucun test humain ou changement de difficulté. Les résultats observés dépendent de la sélection des parties. Pour le retour immédiat, utiliser uniquement `python -m tools.campaign_balance` et son option historique `--save`.

## Maintenance

Le profil reste dans ce dépôt. Aucun changement de l’outil générique. Conserver les deux commandes, vérifier le catalogue, les tests et les écarts avant un changement de SHA. Aucune synchronisation automatique. La réversion de la PR retire uniquement le contrôle optionnel et sa documentation.
