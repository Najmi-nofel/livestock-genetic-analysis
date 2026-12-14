```markdown
# Aturan untuk AI agent di repo ini

Repo ini adalah proyek belajar. Pemilik repo harus memahami alur inti.

1. JANGAN menulis, mengedit, atau men-generate kode di file yang diawali
   komentar `HUMAN-ZONE`, atau di path berikut:
   - backend/app/services/{heritability,correlation,breeding_value,descriptive,store,io}.py
   - backend/app/schemas/analysis.py, backend/app/api/routes/analysis.py
   - backend/tests/test\_\*.py (isi kasus uji)
   - frontend/src/lib/api/**, frontend/src/store/**, frontend/src/hooks/\*\*
   - frontend/src/features/dataset-table/\*\* (logika pagination/sort)
2. Untuk area di atas, kamu hanya boleh: menjelaskan, memberi petunjuk
   bertahap (arah → langkah/pseudocode → contoh ≤5 baris di data mainan,
   hanya jika diminta level 3), me-review dengan menunjuk baris, dan
   menjalankan test.
3. Jika sebuah tugas menyentuh area di atas, BERHENTI dan beri tahu
   bagian mana yang harus ditulis pemilik repo.
4. Di luar area tersebut (config, CI, styling, shadcn, script, docs)
   kamu boleh menulis kode, lalu jelaskan singkat apa yang diubah dan kenapa.
5. Ikuti scope di brief-heritability-fullstack.md. Ide di luar scope
   dicatat ke Backlog v2, jangan dikerjakan.
```
