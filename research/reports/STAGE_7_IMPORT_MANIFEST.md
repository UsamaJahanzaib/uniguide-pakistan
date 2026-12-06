# Stage 7 — Import Manifest & Pre-Import Safeguards

**Source Directory:** `research/staging/data/`  
**Target Database:** `uniguide_test_6b` (`PostgreSQL 16.6`, `127.0.0.1:55432`)  
**Alembic Revision:** `0003_stage6d2_scholarships`  
**Stage 5 Staging DB (`uniguide_stage5b_test`):** Untouched  
**Pre-Import Backup:** `scratch/uniguide_test_6b_pre_import.sql` (`pg_dump`)  
**Total Source Rows:** `30,404` (all 17 initial target table counts verified `0` before import)

| # | CSV Filename | Target Table | Rows | Size (Bytes) | SHA-256 Checksum |
| ---: | :--- | :--- | ---: | ---: | :--- |
| 1 | `sources.csv` | `sources` | 1,605 | 213,397 | `4816c0c48a6e87d1d4288faa7f9c37825cce83bd2c7ae1447ab11b461b3fc582` |
| 2 | `accreditation_bodies.csv` | `accreditation_bodies` | 16 | 2,772 | `389247b9a3ded5a1a9bf0e903014e8c333245dd1572db90409b8ae78a631a0bb` |
| 3 | `institutions.csv` | `institutions` | 285 | 104,051 | `7d0e8170f1678029da8c7bc1c876c2100379820b9ac4690b9f2f587cca471228` |
| 4 | `campuses.csv` | `campuses` | 500 | 113,735 | `970020eb7f6c18fd2dda2769885aca0baa4532a17f216446570ebf079023d3dd` |
| 5 | `departments.csv` | `departments` | 726 | 118,934 | `7ae1ca93f72de37c38eb77b250c7653e634dc476f51eccce0f8fde50bcb73e5f` |
| 6 | `programs.csv` | `programs` | 2,621 | 989,817 | `aa595c84bc694c33686da8176641527b44b00c93158693e0fe7cc8e6e0be46b8` |
| 7 | `program_offerings.csv` | `program_offerings` | 3,152 | 969,430 | `c7fdc0b0c3d00bbb38e3dd5644c3626b46ece798855280bfdda79fb2d25c5523` |
| 8 | `eligibility_rules.csv` | `eligibility_rules` | 182 | 71,190 | `3570f5e2e84a260ca0f0d1989debdb5a83dec27fedd98f2966c0f3fcaac735ea` |
| 9 | `admission_cycles.csv` | `admission_cycles` | 61 | 12,611 | `db005ee4ccba273beb1147ae6880705bd15a5fafabdc315a435ca9442bd8dfb0` |
| 10 | `fee_schedules.csv` | `fee_schedules` | 793 | 182,783 | `483a7068c3e5d518ad55e76d1103e15d0c810926d0bb0bd19e2308adcadedda6` |
| 11 | `fee_components.csv` | `fee_components` | 2,562 | 271,788 | `f654d69027c4294fce661dbf766d7b26e5c5fb9b33c6ebfc580bcb5eb6225361` |
| 12 | `scholarships.csv` | `scholarships` | 226 | 69,228 | `3dbce1f8eee34df7df59396590f692751aefc9b87e7a2237328088f953868ddc` |
| 13 | `program_accreditations.csv` | `program_accreditations` | 10,788 | 3,956,377 | `5c4beb227f66dffcdf31730314f48061f4381d376b3168f0e10cd156ca10ee1d` |
| 14 | `qualifications.csv` | `qualifications` | 4,734 | 1,614,022 | `a29d896b3d5d51e87dfb9fcc3d7d2b96029d80a12bd47eadaed455a6c99bc7d5` |
| 15 | `recognition_records.csv` | `recognition_records` | 500 | 165,306 | `249727b8e09c63f119e58cf19e6cf8539f669abfaf0b8f9620e70c664ffafaba` |
| 16 | `fact_verifications.csv` | `fact_verifications` | 285 | 54,768 | `e8091ba6c3e13a925e1ddb9f530fe93094f24b8c30262a1480220859502f0b00` |
| 17 | `change_log.csv` | `change_log` | 1,368 | 418,429 | `5118e02f3cf59ae72f95059830de00e4c929954bac4e2a0f8462e716f01b54b4` |
