# Provenance

- `swissvotes_dataset.xlsx`: https://swissvotes.ch/page/dataset/swissvotes_dataset.xlsx, retrieved 23 December 2026 (site label "DATASET XLSX 30-11-2026"). sha256 `e68d40ad818d45ec8fa49609bf1c7513fd4d0cc394563bd94bc1ac9228c6dd8d`. Sheets: CITATION, DATA (719 rows, 874 columns).
- Not kept: the CSV of the same data, https://swissvotes.ch/page/dataset/swissvotes_dataset.csv, last modified 29 November 2026 23:53 GMT, sha256 `81b6291dadc75a27cb3186c14469709d7644869e5dc2b14cb9f990311786ea77`. Every column we use is the same except the canton counts (`kt-ja`, `kt-nein`), which the CSV rounds up in 76 votes: the 2010 deportation initiative is 18 to 6 in the CSV, 17.5 to 5.5 in the Excel file. The Excel figures match the canton-by-canton results in both files.
- Not kept: the codebook (German), https://swissvotes.ch/page/dataset/codebook-de.pdf, last modified 12 November 2025, sha256 `8f2911a0f18e5d4f96ed4a5e1968cfbeab1fb2eb91e31bec2c90b0ceee6c4767`.

Licence, from https://swissvotes.ch/page/dataset: "Der Swissvotes-Datensatz und das Codebuch sind unter der Lizenz "Creative Commons Attribution 4.0 International" (CC BY 4.0) verfügbar. Die empfohlene Zitierweise können Sie den jeweiligen Dokumenten entnehmen."

Citation asked for (CITATION sheet): "Swissvotes (2026): Swissvotes – the Database on the Swiss Popular Votes: Dataset. Année Politique Suisse, University of Bern. Online: www.swissvotes.ch. Accessed [Date]."

robots.txt on 23 December 2026: all agents allowed except /auth/, crawl delay 10 seconds.
