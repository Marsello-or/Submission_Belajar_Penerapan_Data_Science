# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan

## Business Understanding
Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah menghasilkan banyak lulusan dengan reputasi baik. Namun, banyak siswa yang tidak menyelesaikan pendidikannya (*dropout*). Dari 4.424 siswa dalam data, **1.421 siswa (32%) dropout**.

Tingginya dropout merugikan institusi dari beberapa sisi:
- **Finansial**: setiap siswa yang dropout menghilangkan pendapatan uang kuliah untuk sisa masa studinya.
- **Reputasi dan akreditasi**: tingkat kelulusan merupakan salah satu indikator mutu institusi.
- **Sosial**: siswa kehilangan kesempatan memperoleh gelar.

Jaya Jaya Institut ingin mendeteksi siswa yang berisiko dropout **sedini mungkin** agar dapat diberikan bimbingan khusus, serta membutuhkan dashboard untuk memahami data dan memonitor performa siswa.

### Permasalahan Bisnis
1. Berapa besar tingkat dropout saat ini dan berapa potensi kerugian finansialnya?
2. Faktor apa saja yang paling membedakan siswa yang dropout dengan siswa yang lulus?
3. Apakah risiko dropout dapat diprediksi secara akurat pada akhir semester 1, sehingga intervensi masih dapat dilakukan?
4. Bagaimana institusi dapat memonitor performa siswa dan memprioritaskan siswa yang perlu diintervensi?

### Cakupan Proyek
1. Analisis data (EDA) untuk menemukan faktor-faktor yang berkaitan dengan dropout.
2. Pengembangan model machine learning untuk memprediksi status siswa (Dropout, Enrolled, Graduate) menggunakan data yang tersedia sampai akhir semester 1.
3. Penentuan threshold sistem peringatan dini agar minimal 80% siswa yang akan dropout dapat terdeteksi.
4. Perhitungan dampak finansial dropout dan potensi pendapatan yang dapat diselamatkan.
5. Business dashboard di Looker Studio untuk monitoring performa siswa.
6. Prototype aplikasi prediksi berbasis Streamlit yang di-deploy ke Streamlit Community Cloud.
7. Rekomendasi action items bagi institusi.

### Persiapan

Sumber data: [Students' Performance – Dicoding](https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/README.md), berasal dari dataset *Predict Students' Dropout and Academic Success* (Realinho dkk., 2022) – [UCI Machine Learning Repository](https://doi.org/10.24432/C5MC89).

Setup environment:

**Menjalankan notebook**
- Buka `notebook.ipynb` di Google Colab, lalu pilih **Runtime → Run all**. Data dibaca langsung dari URL GitHub Dicoding, sehingga tidak perlu mengunggah file.
- Notebook menghasilkan `model/model.joblib` (model untuk aplikasi Streamlit) dan `data_dashboard.csv` (data untuk dashboard).

**Menjalankan proyek secara lokal**
```
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

Atau menggunakan conda:
```
conda create --name jaya-jaya python=3.12
conda activate jaya-jaya
pip install -r requirements.txt
```

Struktur folder proyek:
```
submission
├── model
│   └── model.joblib
├── notebook.ipynb
├── app.py
├── contoh_input.csv
├── data_dashboard.csv
├── README.md
├── requirements.txt
└── marsello_ormanda-dashboard.png
```

## Business Dashboard
Dashboard dibuat menggunakan **Looker Studio** dengan sumber data `data_dashboard.csv` hasil notebook (diunggah ke Google Sheets). Dashboard membantu pihak akademik memahami kondisi siswa secara keseluruhan sekaligus memantau siswa aktif yang berisiko dropout. Dashboard terdiri dari dua halaman.

**Halaman 1 – Overview & Faktor Risiko**
- **Ringkasan utama**: total siswa (4.424), jumlah dropout (1.421), dropout rate (32,1%), graduate rate (49,9%), dan jumlah siswa aktif yang terdeteksi berisiko (325).
- **Komposisi status siswa**: Graduate, Dropout, dan Enrolled.
- **Faktor akademik**: dropout rate berdasarkan approval rate semester 1. Siswa yang tidak lulus satu unit pun memiliki dropout rate sekitar 92%, sedangkan siswa yang lulus semua unit hanya sekitar 9%.
- **Segmentasi akademik × pembayaran**: siswa berakademik baik tetapi menunggak tetap memiliki dropout rate sekitar 71%.
- **Faktor finansial dan demografis**: dropout rate berdasarkan status pelunasan uang kuliah, beasiswa, kelompok usia, dan kelengkapan data orang tua.
- **Program studi dan jalur pendaftaran**: dropout rate per program studi dan per jalur pendaftaran.
- **Filter**: program studi, gender, waktu kuliah, dan status beasiswa.

**Halaman 2 – Monitoring Siswa Aktif**
- Jumlah siswa aktif (*Enrolled*) dan siswa yang terdeteksi berisiko berdasarkan prediksi model.
- Proporsi tingkat risiko siswa aktif.
- Program studi dengan siswa berisiko terbanyak.
- Siswa berisiko berdasarkan segmen akademik dan pembayaran. Dari 325 siswa aktif berisiko, 132 siswa memiliki akademik buruk tetapi pembayaran lancar (membutuhkan pendampingan akademik), sedangkan 36 siswa memiliki akademik baik tetapi menunggak (membutuhkan bantuan finansial).
- Daftar siswa prioritas intervensi, diurutkan dari peluang dropout tertinggi.

Link dashboard: https://datastudio.google.com/reporting/817b1dbe-4e19-43aa-b34c-b1e587464d69

## Menjalankan Sistem Machine Learning
Prototype sistem machine learning berupa aplikasi **Sistem Peringatan Dini Dropout** yang dibuat dengan Streamlit. Aplikasi memiliki tiga menu:
1. **Prediksi Satu Siswa**: mengisi formulir data pendaftaran, data pribadi dan finansial, serta performa semester 1. Aplikasi menampilkan peluang Dropout, Enrolled, dan Graduate, tingkat risiko (Tinggi, Sedang, Rendah), dan rekomendasi tindakan.
2. **Prediksi Banyak Siswa (CSV)**: mengunggah file CSV dengan format kolom yang sama seperti dataset asli. Aplikasi menampilkan daftar siswa yang diurutkan dari risiko tertinggi dan hasilnya dapat diunduh. File `contoh_input.csv` dapat digunakan untuk mencoba fitur ini.
3. **Tentang Model**: ringkasan performa dan keterbatasan model.

Tingkat risiko ditentukan dari peluang dropout:
- **Tinggi**: ≥ 50%
- **Sedang**: 25% – 50% (threshold 25% dipilih agar minimal 80% siswa yang akan dropout terdeteksi)
- **Rendah**: < 25%

Cara menjalankan prototype secara lokal:
```
pip install -r requirements.txt
streamlit run app.py
```
Aplikasi akan terbuka di browser pada alamat `http://localhost:8501`.

Link prototype (Streamlit Community Cloud): https://submissionbelajarpenerapandatascience-gqjqislpyvh3tqy2euzvu6.streamlit.app

## Conclusion
1. **Tingkat dropout dan dampak finansial.** Sekitar 32% siswa dropout. Dengan rata-rata biaya SPP/UKT sekitar Rp3,18 juta per semester (BPS, Statistik Penunjang Pendidikan 2024) dan masa studi 8 semester, setiap siswa yang dropout setelah semester 2 menghilangkan sekitar Rp19,1 juta pendapatan, atau sekitar **Rp27,1 miliar** untuk seluruh siswa dropout dalam data.

2. **Faktor utama dropout.**
   - **Performa akademik semester 1** adalah sinyal terkuat. Siswa yang tidak lulus satu unit pun di semester 1 memiliki dropout rate sekitar 92%, sedangkan siswa yang lulus semua unit hanya sekitar 9%.
   - **Status pembayaran uang kuliah**: siswa yang menunggak memiliki dropout rate sekitar 87%. Siswa berakademik baik tetapi menunggak tetap memiliki dropout rate sekitar 71%, menunjukkan adanya kelompok yang terkendala finansial.
   - **Beasiswa**: penerima beasiswa hanya sekitar 12% yang dropout, dibandingkan 39% pada non-penerima.
   - **Umur dan jalur masuk**: siswa berumur di atas 25 tahun, jalur *Over 23 years old*, dan kelas malam memiliki risiko jauh lebih tinggi.
   - **Data orang tua tidak lengkap**: dropout rate sekitar 67%, tetap tinggi di setiap kelompok umur.
   - **Program studi**: Equinculture, Informatics Engineering, dan Management (evening) memiliki dropout rate di atas 50%.
   - Pendidikan dan pekerjaan orang tua **tidak** berpengaruh terhadap dropout.

3. **Deteksi dini pada akhir semester 1 dapat dilakukan.** Model Logistic Regression (dipilih dari perbandingan dengan Random Forest dan Gradient Boosting) mencapai macro F1 0,67 pada data uji. Dengan threshold 25%, sistem menangkap **84% siswa yang akan dropout** dengan precision 67%, lebih baik dibandingkan aturan sederhana berbasis approval rate yang hanya menangkap sekitar 60%.

4. **Potensi penyelamatan.** Jika model diterapkan pada seluruh siswa dan hanya 10% intervensi yang berhasil, sekitar 119 siswa dapat dipertahankan (sekitar Rp2,3 miliar pendapatan). Pada tingkat keberhasilan 25%, pendapatan yang terselamatkan mencapai sekitar Rp5,7 miliar. Dari 794 siswa yang masih *Enrolled*, sekitar 325 siswa terdeteksi berisiko dan dapat menjadi prioritas intervensi.

5. **Keterbatasan.** Model menunjukkan hubungan, bukan sebab-akibat. Recall dropout untuk siswa perempuan (76%) lebih rendah dibandingkan siswa laki-laki (92%), dan waktu pencatatan status pembayaran pada data tidak diketahui. Hasil model perlu dilengkapi dengan penilaian pembimbing akademik.

### Rekomendasi Action Items
- **Jalankan sistem peringatan dini setiap akhir semester 1** dan prioritaskan siswa dengan risiko Tinggi dan Sedang untuk konseling akademik sebelum semester 2 dimulai.
- **Berikan bantuan finansial terarah** (skema cicilan, beasiswa darurat, prioritas beasiswa) kepada siswa yang performa akademiknya baik tetapi menunggak uang kuliah, karena kendala mereka adalah biaya, bukan kemampuan.
- **Adakan pendampingan akademik intensif** (mentoring, tutor sebaya) bagi siswa dengan approval rate semester 1 di bawah atau sama dengan 50%.
- **Sediakan program dukungan fleksibel** bagi siswa dewasa, jalur *Over 23 years old*, dan kelas malam, misalnya jadwal yang lebih fleksibel dan materi daring.
- **Pantau status pembayaran secara rutin** dan jadikan keterlambatan pembayaran sebagai sinyal untuk menghubungi siswa lebih awal.
- **Wajibkan kelengkapan data pendaftaran** dan tindak lanjuti siswa dengan data orang tua yang tidak lengkap.
- **Evaluasi program studi dengan dropout tertinggi** (Equinculture, Informatics Engineering, Management evening) dari sisi kurikulum dan proses orientasi siswa baru.
- **Pantau performa model secara berkala**, termasuk per kelompok gender, dan latih ulang model menggunakan data terbaru.
