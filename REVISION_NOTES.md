# Átdolgozási jegyzetek (Abonyi János, 2026-12-17, szóban)

Döntés: a könyvnek teljesen újra nekifutunk, jóval alaposabban.

1. Dizájn: a Python-csomagok (srdkit, alarmkit) dokumentációjának külsejét kövesse, ne a tankönyvsorozatét.
2. Cím: „Data Reconciliation in Python” vagy hasonló; „soft sensor” ne legyen a címben.
3. Előszó: az első mondat érthetetlen; frappánsabb felvezetés.
4. Alcím/keretezés: tágabb kör – mindenhol, ahol modell és adat találkozik (pl. helymeghatározás); a folyamatmérnök azonnal találja meg a kapcsolódást.
5. III. rész: nem soft sensor, hanem a rekonsziliáció és a modellezés/modellidentifikáció integrációja; a soft sensor legfeljebb alkalmazási példa.
6. Sok koncepcionális TikZ-ábra (bizonytalanság, redundancia, megfigyelhetőség stb.).
7. Minden folyamatábra klasszikus P&I-stílusban, egyenes/derékszögű vonalakkal (1.3, 2.1 és az összes többi).
8. Egységes nevezéktan (jelöléstáblázat), az egyenletek, ábrák és kód összhangban; a folyamatmodell felépítése a gráfból lépésenként (folyamatábra → gráf → incidenciamátrix → mérlegek).
9. 2.2. ábra: átfedések; rendes P&I-példán mért/nem mért, redundáns/nem redundáns; bővítés fokozatos példasorral (mérőről mérőre).
10. 2.3. ábra: lelógó változók; a CSTR-példát újragondolni; öncélú kód kerüljön ki – kód csak ott, ahol állítást támaszt alá, a többi notebookba.
11. 2. fejezet teljes újraírása, világos ívvel (nyitás, folyamat→gráf→egyenletek, megfigyelhetőség/redundancia, dinamikus modell csak amennyire kell, összefoglaló).
12. 3. fejezet teljes újraírása a klasszikus monográfiák (Narasimhan–Jordache, Romagnoli–Sánchez, Veverka–Madron, Bagajewicz) felépítésével: formális feladat, minden szimbólum (y, x, z, A, Σ…) definiálva és az ábrán visszakereshető; teljesen mért eset; részben mért eset (projekció, nem mért változók becslése); osztályozás; pontosságjavulás.
13. Nemlineáris fejezet teljes újraírása: bilineáris eset külön, mitől nemlineáris, rendes példa, termodinamikai összefüggések rekonsziliálása. Hiányzó feltevések: mérési hibák, modellhibák (és kezelésük), nem Gauss-eloszlású hibák.
14. Korszerű eljárások (Bayes-i, MHE, részecskeszűrő, adatvezérelt/IPCA, kovarianciabecslés, fizikával informált ML) – irodalomkereséssel.
15. Optimalizálás: Lagrange-megoldás, QP, SQP, belsőpontos módszerek, Python-eszközök (SciPy, Pyomo/IPOPT, CasADi).
16. PCA és rekonsziliáció megfeleltetése korábban, rövid elméleti részként.
17. Hibrid/félmechanisztikus soft sensor fejezet kikerül.
18. Adatfúzió fejezet kikerül (legfeljebb: több műszer egyesítése mint rekonsziliáció); a hierarchikus rekonsziliáció marad, alaposan kidolgozva.

## Munkaterv (Claude, 2026-12-17)
- Koncepció: DESIGN.md (13 fejezet, jelölés, futó példák, irodalom).
- Infrastruktúra: az alarmkit mintájára LaTeX-könyv (book/), Sphinx-dokumentáció galériával (docs/), examples/<szakasz>/plot_*.py snippetekkel, EPUB és webkiadás (book/epub, book/web), workflow-k.
- A régi Quarto-könyv tartalma: /tmp/oldbook (csak forrásként).
- Haladás: lásd a feladatlistát; fejezetenként: példaszkript → futtatás → LaTeX-szöveg → TikZ.
