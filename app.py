import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Jaya Jaya Institut - Prediksi Dropout", page_icon="🎓", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load("model/model.joblib")


artefak = load_model()
model = artefak["model"]
threshold = float(artefak["threshold"])
kolom_kategori = artefak["kolom_kategori"]
kolom_numerik = artefak["kolom_numerik"]
fitur = kolom_kategori + kolom_numerik

course_map = {
    33: "Biofuel Production Technologies", 171: "Animation and Multimedia Design",
    8014: "Social Service (evening)", 9003: "Agronomy", 9070: "Communication Design",
    9085: "Veterinary Nursing", 9119: "Informatics Engineering", 9130: "Equinculture",
    9147: "Management", 9238: "Social Service", 9254: "Tourism", 9500: "Nursing",
    9556: "Oral Hygiene", 9670: "Advertising and Marketing Management", 9773: "Journalism and Communication",
    9853: "Basic Education", 9991: "Management (evening)",
}

application_mode_map = {
    1: "1st phase - general contingent", 2: "Ordinance No. 612/93", 5: "1st phase - special contingent (Azores)",
    7: "Holders of other higher courses", 10: "Ordinance No. 854-B/99", 15: "International student (bachelor)",
    16: "1st phase - special contingent (Madeira)", 17: "2nd phase - general contingent",
    18: "3rd phase - general contingent", 26: "Ordinance No. 533-A/99, item b2 (Different Plan)",
    27: "Ordinance No. 533-A/99, item b3 (Other Institution)", 39: "Over 23 years old", 42: "Transfer",
    43: "Change of course", 44: "Technological specialization diploma holders",
    51: "Change of institution/course", 53: "Short cycle diploma holders",
    57: "Change of institution/course (International)",
}

previous_qualification_map = {
    1: "Secondary education", 2: "Higher education - bachelor's degree", 3: "Higher education - degree",
    4: "Higher education - master's", 5: "Higher education - doctorate", 6: "Frequency of higher education",
    9: "12th year of schooling - not completed", 10: "11th year of schooling - not completed",
    12: "Other - 11th year of schooling", 14: "10th year of schooling", 15: "10th year of schooling - not completed",
    19: "Basic education 3rd cycle (9th/10th/11th year)", 38: "Basic education 2nd cycle (6th/7th/8th year)",
    39: "Technological specialization course", 40: "Higher education - degree (1st cycle)",
    42: "Professional higher technical course", 43: "Higher education - master (2nd cycle)",
}

marital_map = {1: "Single", 2: "Married", 3: "Widower", 4: "Divorced", 5: "Facto union", 6: "Legally separated"}

nationality_map = {
    1: "Portuguese", 2: "German", 6: "Spanish", 11: "Italian", 13: "Dutch", 14: "English", 17: "Lithuanian",
    21: "Angolan", 22: "Cape Verdean", 24: "Guinean", 25: "Mozambican", 26: "Santomean", 32: "Turkish",
    41: "Brazilian", 62: "Romanian", 100: "Moldova (Republic of)", 101: "Mexican", 103: "Ukrainian",
    105: "Russian", 108: "Cuban", 109: "Colombian",
}

kolom_wajib_csv = [
    "Application_mode", "Application_order", "Course", "Daytime_evening_attendance", "Previous_qualification",
    "Previous_qualification_grade", "Admission_grade", "Marital_status", "Nacionality", "Displaced",
    "Educational_special_needs", "Debtor", "Tuition_fees_up_to_date", "Gender", "Scholarship_holder",
    "Age_at_enrollment", "International", "Mothers_qualification", "Fathers_qualification",
    "Mothers_occupation", "Fathers_occupation",
    "Curricular_units_1st_sem_credited", "Curricular_units_1st_sem_enrolled",
    "Curricular_units_1st_sem_evaluations", "Curricular_units_1st_sem_approved",
    "Curricular_units_1st_sem_grade", "Curricular_units_1st_sem_without_evaluations",
]


def pilih(label, mapping, default, key=None):
    kode = list(mapping.keys())
    return st.selectbox(label, kode, index=kode.index(default), format_func=lambda k: mapping[k], key=key)


def ya_tidak(label, default=False, key=None):
    return 1 if st.radio(label, ["Tidak", "Ya"], index=int(default), horizontal=True, key=key) == "Ya" else 0


def tambah_fitur_turunan(data):
    data = data.copy()
    enrolled = data["Curricular_units_1st_sem_enrolled"]
    data["approval_rate_1st"] = (data["Curricular_units_1st_sem_approved"] / enrolled.replace(0, np.nan)).fillna(0)
    data["no_curricular_record"] = (enrolled == 0).astype(int)
    if "parent_info_incomplete" not in data.columns:
        data["parent_info_incomplete"] = (
            (data["Mothers_qualification"] == 34) | (data["Fathers_qualification"] == 34) |
            data["Mothers_occupation"].isin([0, 90, 99]) | data["Fathers_occupation"].isin([0, 90, 99])
        ).astype(int)
    return data


def tingkat_risiko(prob_dropout):
    if prob_dropout >= 0.5:
        return "Tinggi"
    if prob_dropout >= threshold:
        return "Sedang"
    return "Rendah"


def buat_rekomendasi(siswa, prob):
    rekomendasi = []
    approval = siswa["approval_rate_1st"]
    if siswa["Tuition_fees_up_to_date"] == 0 and approval > 0.5:
        rekomendasi.append("💰 **Bantuan finansial**: akademik siswa baik tetapi pembayaran menunggak. Tawarkan skema cicilan atau beasiswa darurat.")
    elif siswa["Tuition_fees_up_to_date"] == 0:
        rekomendasi.append("💬 **Konseling menyeluruh**: siswa menunggak dan performa akademiknya rendah. Gali kendala akademik sekaligus finansial.")
    if siswa["no_curricular_record"] == 0 and approval <= 0.5:
        rekomendasi.append("📚 **Pendampingan akademik**: siswa lulus 50% unit atau kurang di semester 1. Jadwalkan mentoring dan tutor sebaya.")
    if siswa["Debtor"] == 1:
        rekomendasi.append("🧾 **Tindak lanjut tunggakan**: siswa tercatat memiliki utang. Koordinasikan dengan bagian keuangan.")
    if siswa["Age_at_enrollment"] > 25 or siswa["Daytime_evening_attendance"] == 0:
        rekomendasi.append("🕒 **Dukungan fleksibel**: siswa dewasa atau kelas malam. Pertimbangkan jadwal fleksibel dan materi daring.")
    if siswa["parent_info_incomplete"] == 1:
        rekomendasi.append("📝 **Lengkapi data siswa**: data orang tua tidak lengkap, yang berkaitan dengan risiko dropout lebih tinggi.")
    if siswa["Scholarship_holder"] == 0 and prob[0] >= threshold:
        rekomendasi.append("🎓 **Cek kelayakan beasiswa**: penerima beasiswa memiliki dropout rate jauh lebih rendah.")
    if not rekomendasi:
        rekomendasi.append("✅ Tidak ada faktor risiko menonjol. Lanjutkan pemantauan rutin setiap semester.")
    return rekomendasi


st.title("🎓 Sistem Peringatan Dini Dropout")
st.caption("Jaya Jaya Institut · Prediksi status siswa menggunakan data pendaftaran dan performa semester 1")

with st.sidebar:
    st.header("Tentang aplikasi")
    st.write(
        "Aplikasi ini memprediksi peluang siswa menjadi **Dropout**, **Enrolled** (masih terdaftar/lulus terlambat), "
        "atau **Graduate** berdasarkan data sampai akhir semester 1."
    )
    st.subheader("Tingkat risiko dropout")
    st.markdown(
        f"- 🔴 **Tinggi**: peluang dropout ≥ 50%\n"
        f"- 🟠 **Sedang**: peluang dropout {threshold:.0%} – 50%\n"
        f"- 🟢 **Rendah**: peluang dropout < {threshold:.0%}"
    )
    st.caption(f"Threshold {threshold:.0%} dipilih agar sistem menangkap minimal 80% siswa yang akan dropout.")

tab_satu, tab_banyak, tab_model = st.tabs(["👤 Prediksi Satu Siswa", "📂 Prediksi Banyak Siswa (CSV)", "ℹ️ Tentang Model"])

with tab_satu:
    with st.form("form_siswa"):
        st.subheader("Data pendaftaran")
        c1, c2, c3 = st.columns(3)
        with c1:
            course = pilih("Program studi", course_map, 9500)
            attendance = st.radio("Waktu kuliah", ["Siang", "Malam"], horizontal=True)
        with c2:
            application_mode = pilih("Jalur pendaftaran", application_mode_map, 1)
            application_order = st.slider("Urutan pilihan program studi (0 = pilihan pertama)", 0, 9, 1)
        with c3:
            previous_qualification = pilih("Pendidikan sebelumnya", previous_qualification_map, 1)
            previous_grade = st.number_input("Nilai pendidikan sebelumnya (0-200)", 0.0, 200.0, 133.0, step=0.5)
            admission_grade = st.number_input("Nilai masuk (0-200)", 0.0, 200.0, 127.0, step=0.5)

        st.subheader("Data pribadi dan finansial")
        c1, c2, c3 = st.columns(3)
        with c1:
            age = st.number_input("Umur saat mendaftar", 17, 70, 20)
            gender = st.radio("Gender", ["Perempuan", "Laki-laki"], horizontal=True)
            marital = pilih("Status pernikahan", marital_map, 1)
            nationality = pilih("Kewarganegaraan", nationality_map, 1)
        with c2:
            tuition = ya_tidak("Uang kuliah dibayar tepat waktu?", default=True)
            debtor = ya_tidak("Memiliki tunggakan (debtor)?")
            scholarship = ya_tidak("Penerima beasiswa?")
        with c3:
            displaced = ya_tidak("Berasal dari luar daerah (displaced)?")
            special_needs = ya_tidak("Memiliki kebutuhan khusus?")
            international = ya_tidak("Mahasiswa internasional?")
            parent_complete = ya_tidak("Data orang tua lengkap?", default=True)

        st.subheader("Performa semester 1")
        c1, c2, c3 = st.columns(3)
        with c1:
            enrolled = st.number_input("Unit yang diambil", 0, 30, 6)
            credited = st.number_input("Unit yang dikreditkan (credited)", 0, 30, 0)
        with c2:
            approved = st.number_input("Unit yang lulus", 0, 30, 5)
            evaluations = st.number_input("Jumlah evaluasi/ujian", 0, 50, 8)
        with c3:
            grade = st.number_input("Rata-rata nilai (0-20)", 0.0, 20.0, 12.0, step=0.1)
            without_eval = st.number_input("Unit tanpa evaluasi", 0, 30, 0)

        submit = st.form_submit_button("🔍 Prediksi", type="primary", width="stretch")

    if submit:
        if approved > enrolled:
            st.warning("Jumlah unit yang lulus tidak boleh lebih besar dari unit yang diambil.")
        else:
            siswa = pd.DataFrame([{
                "Application_mode": application_mode, "Course": course,
                "Previous_qualification": previous_qualification, "Marital_status": marital,
                "Nacionality": nationality, "Application_order": application_order,
                "Daytime_evening_attendance": 1 if attendance == "Siang" else 0,
                "Previous_qualification_grade": previous_grade, "Admission_grade": admission_grade,
                "Displaced": displaced, "Educational_special_needs": special_needs, "Debtor": debtor,
                "Tuition_fees_up_to_date": tuition, "Gender": 1 if gender == "Laki-laki" else 0,
                "Scholarship_holder": scholarship, "Age_at_enrollment": age, "International": international,
                "Curricular_units_1st_sem_credited": credited, "Curricular_units_1st_sem_enrolled": enrolled,
                "Curricular_units_1st_sem_evaluations": evaluations, "Curricular_units_1st_sem_approved": approved,
                "Curricular_units_1st_sem_grade": grade, "Curricular_units_1st_sem_without_evaluations": without_eval,
                "parent_info_incomplete": 1 - parent_complete,
            }])
            siswa = tambah_fitur_turunan(siswa)
            prob = model.predict_proba(siswa[fitur])[0]
            risiko = tingkat_risiko(prob[0])

            st.divider()
            st.subheader("Hasil prediksi")
            if risiko == "Tinggi":
                st.error(f"🔴 Risiko dropout **TINGGI** — peluang dropout {prob[0]:.0%}")
            elif risiko == "Sedang":
                st.warning(f"🟠 Risiko dropout **SEDANG** — peluang dropout {prob[0]:.0%}")
            else:
                st.success(f"🟢 Risiko dropout **RENDAH** — peluang dropout {prob[0]:.0%}")

            m1, m2, m3 = st.columns(3)
            m1.metric("Dropout", f"{prob[0]:.0%}")
            m2.metric("Enrolled (lulus terlambat)", f"{prob[1]:.0%}")
            m3.metric("Graduate", f"{prob[2]:.0%}")

            if prob[1] >= max(prob[0], prob[2]):
                st.info("Peluang **Enrolled** paling tinggi: siswa berisiko tidak lulus tepat waktu. Pantau progres studinya.")

            st.subheader("Rekomendasi tindakan")
            for item in buat_rekomendasi(siswa.iloc[0], prob):
                st.markdown(f"- {item}")

with tab_banyak:
    st.write(
        "Unggah file CSV dengan format kolom yang sama seperti dataset asli (separator `;` atau `,`). "
        "Kolom semester 2 dan kolom `Status` tidak diperlukan dan akan diabaikan."
    )
    with st.expander("Lihat kolom yang wajib ada"):
        st.code(", ".join(kolom_wajib_csv))

    file = st.file_uploader("Unggah file CSV", type="csv")
    if file is not None:
        data = pd.read_csv(file, sep=None, engine="python")
        kolom_kurang = [k for k in kolom_wajib_csv if k not in data.columns]
        if kolom_kurang:
            st.error("Kolom berikut tidak ditemukan: " + ", ".join(kolom_kurang))
        else:
            data = tambah_fitur_turunan(data)
            prob_semua = model.predict_proba(data[fitur])

            hasil = pd.DataFrame({
                "Program studi": data["Course"].map(course_map),
                "Umur": data["Age_at_enrollment"],
                "Approval rate sem 1": (data["approval_rate_1st"] * 100).round(0),
                "Uang kuliah lancar": data["Tuition_fees_up_to_date"].map({1: "Ya", 0: "Tidak"}),
                "Peluang Dropout (%)": (prob_semua[:, 0] * 100).round(1),
                "Peluang Enrolled (%)": (prob_semua[:, 1] * 100).round(1),
                "Peluang Graduate (%)": (prob_semua[:, 2] * 100).round(1),
            })
            hasil["Tingkat risiko"] = [tingkat_risiko(p) for p in prob_semua[:, 0]]
            hasil = hasil.sort_values("Peluang Dropout (%)", ascending=False)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total siswa", len(hasil))
            m2.metric("🔴 Risiko tinggi", (hasil["Tingkat risiko"] == "Tinggi").sum())
            m3.metric("🟠 Risiko sedang", (hasil["Tingkat risiko"] == "Sedang").sum())
            m4.metric("🟢 Risiko rendah", (hasil["Tingkat risiko"] == "Rendah").sum())

            st.dataframe(hasil, width="stretch", hide_index=True)
            st.download_button("⬇️ Unduh hasil prediksi", hasil.to_csv(index=False).encode("utf-8"),
                               "hasil_prediksi_dropout.csv", "text/csv")

with tab_model:
    st.subheader("Ringkasan model")
    st.markdown(
        f"""
- **Algoritma**: Logistic Regression (dipilih dari perbandingan Logistic Regression, Random Forest, dan Gradient Boosting).
- **Data**: 4.424 siswa, fitur pendaftaran dan performa semester 1.
- **Target**: Dropout, Enrolled, Graduate.
- **Performa pada data uji**: macro F1 0,67; dengan threshold {threshold:.0%}, sistem menangkap sekitar 84% siswa yang akan dropout (precision 67%).
- **Faktor paling berpengaruh**: unit lulus dan approval rate semester 1, status pembayaran uang kuliah, nilai semester 1, dan program studi.
"""
    )
    st.subheader("Keterbatasan")
    st.markdown(
        """
- Model mempelajari pola dari data historis dan menunjukkan hubungan, bukan sebab-akibat.
- Recall dropout untuk siswa perempuan lebih rendah dibandingkan siswa laki-laki, sehingga hasil model perlu dilengkapi dengan penilaian pembimbing akademik.
- Waktu pencatatan status pembayaran pada data tidak diketahui.
"""
    )
