# R09.A.03.D.10 — Qualification structurelle provisoire
Run 48097942811 success; commit 4300c86d706e0499eec21199444c376df9186581. Artifact 16182644442, 898320 bytes, ZIP test OK, local SHA256 1e8befc5e25a8cae70c862dc73aebdae0dab2511580042db9e8b56c494ac1fee. Source SHA256 35419d840515fa73d9ea9665f29a3c286924edc12bad2738b800269144629a3a; local D02 candidate SHA256 89505812402d36c7c074d8a4e880a9ac21dcc7f0a3f42f42524738e969956a8a.
1136 snapshots, 2145 complete pairs, 546 positive pairs including one deferred MUI internal pair; 103307 occurrences, 56 unique exported blobs, 152 repo/blob targets, no missing occurrences or sizes. D02 cross-partition: 414 positive pairs, 11 unique blobs, 425 pair/blob incidences. Path-based qualification (not content review):
- e69de29bb2d1d6434b8b29ae775ad8c2e48c5391: 0 bytes, 398 pairs; empty.
- 8b137891791fe96927ad78e64b0aad7bded08bdc: 1 byte, 11 pairs; trivial size, content not inspected.
- 11f02fe2a0061d6e6e1f271b21da95423b448b32: 38 bytes, 5 pairs; vite-env.d.ts, tooling.
- 4f11a03dc6cc37f2b5105c08f2e7b24c603ab2f4: 201 bytes, 2 pairs; next-env.d.ts, tooling.
- 09eb37a2cbfcf63df1ef72d46a2147296e011eb1: 5097304 bytes, 2 pairs; .yarn/releases/yarn-1.22.4.js, probable bundled tool.
- b34635693143ac308ba6d22c29554e5631f64b74: 827 bytes, 1 pair; Javadoc script.
- b901097f2db6e50097dc0b222204a88f8cea1609: 4941 bytes, 1 pair; MavenWrapperDownloader.java.
- c4c6022f2982e8dae64cebd6b9a2b59f2547faad and fc6c299b73e792ef288e785c22393a5df9dded4b: 89501 and 288580 bytes, 1 pair each; jQuery documentation assets.
- f63fa9a1b2a875081da3606fc4578ee5a94abb8c: 9952 bytes, 1 pair; gtest-spi.h, probable test dependency.
- ff8b4c56321a3362fc00224b01800f62466f9a1f: 19 bytes, 2 pairs; MUI source entrypoints and Svelte test configs, unresolved content.
Nlohmann/Pony 44 common blobs paths point to Google Benchmark (benchmarks/thirdparty/benchmark and lib/gbenchmark); same D02 partition; no additional merge justified by path evidence alone. No gold consulted; no claim of task-specific irrelevance or absence of modified clones. Keep 61 provisional families; no lock. Next: retrieve exact 11 blobs, verify bytes and provenance, review 19-byte fragment, test filtering, ancestry and near-duplicate audit, archive D02 and reproduce. TTC-R and KONTeX untouched.
