# TTAD Subject Material

Authors: [Dr. Isaac Lera](https://personal.uib.es/isaac.lera), [Dr. Miquel Miró](https://personal.uib.cat/miquel.miro) <br/>
Official web site: [https://cep.uib.cat/master/MAD2/12174/index.html](https://cep.uib.cat/master/MAD2/12174/index.html) <br/>
Edition: 2026-27, v0.1<br/>

## How to read the doc

Documentation available at: [https://ttad.readthedocs.io/](https://ttad.readthedocs.io/)

- Spanish: notebooks in `notebooks/`, index in `docs/index.rst`.
- Catalan: notebooks in `notebooks_ca/`, index in `docs/index_ca.rst`. Read the Docs builds it as a separate project (language *Catalan*) linked as a translation of the main one.

## Updating the Catalan version

Edit the Spanish notebook first, run it and save it. Never edit the code or the outputs in `notebooks_ca/`: they are always copied from the Spanish notebook. Only the text and the code comments are translated.

```bash
python docs/traduccion_ca.py check                      # what is missing or out of date
python docs/traduccion_ca.py extract NB > cells.txt     # Spanish cells still to be translated
# translate cells.txt into Catalan, keeping the %%%% lines
python docs/traduccion_ca.py apply NB cells.txt         # write notebooks_ca/NB
python docs/traduccion_ca.py sync                       # copy data/ and images/
```

`NB` is the path inside `notebooks/`, for example `01_Python/01_BasicConcepts.ipynb`. A new notebook must be added to both `docs/index.rst` and `docs/index_ca.rst`.
