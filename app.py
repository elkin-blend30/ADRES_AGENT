"""
app.py — ADRES AI. Soporta PDFs de cualquier tamaño sin trabarse.
"""

import streamlit as st
from config.settings import validate
from services.pdf_service import extract_pages
from services.classification_service import classify_page, clear_cache
from services.grouping_service import group_consecutive_pages
from services.export_service import generate_grouped_pdfs, generate_merged_by_type

st.set_page_config(page_title="ADRES AI Agent", layout="wide")
st.title("🤖 ADRES AI — Segmentador Inteligente Documental")

is_valid, error_msg = validate()
if not is_valid:
    st.error(error_msg)
    st.stop()

uploaded_file = st.file_uploader("Sube un PDF clínico", type=["pdf"])

if uploaded_file:
    reader, pages = extract_pages(uploaded_file)

    col1, col2, col3 = st.columns(3)
    col1.metric("📄 Total páginas", len(pages))
    col2.metric("📁 Archivo", uploaded_file.name[:25])
    col3.metric("⚖️ Tamaño", f"{uploaded_file.size / 1024:.1f} KB")

    if st.button("🚀 Procesar y generar PDFs"):

        clear_cache()

        results             = []
        prev_classification = None
        errores             = []

        progress_bar = st.progress(0, text="Iniciando análisis...")
        status_box   = st.empty()

        for i, page in enumerate(pages):
            try:
                progress_bar.progress(
                    (i + 1) / len(pages),
                    text=f"Analizando página {i + 1} de {len(pages)}..."
                )

                classification = classify_page(page["text"], prev_classification)

                status_box.info(
                    f"📄 Pág. {page['page_number']} → "
                    f"**{classification['abbr']}** — {classification['name']}  \n"
                    f"_{classification['justification']}_"
                )

                results.append({**page, "classification": classification})
                prev_classification = classification

            except Exception as e:
                errores.append(f"Pág. {page['page_number']}: {str(e)}")
                results.append({
                    **page,
                    "classification": {
                        "code":            "099",
                        "abbr":            "OTR",
                        "name":            "Otros",
                        "group":           "Sin Clasificar",
                        "justification":   f"Error al procesar: {str(e)}",
                        "is_strong_start": False,
                    }
                })

        progress_bar.empty()
        status_box.empty()

        if errores:
            with st.expander(f"⚠️ {len(errores)} página(s) con advertencias"):
                for e in errores:
                    st.warning(e)

        grouped = group_consecutive_pages(results)

        st.subheader("📋 Segmentación detectada")
        st.dataframe([
            {
                "Páginas":  f"{b[0]['page_number']} – {b[-1]['page_number']}",
                "Código":   b[0]["classification"]["code"],
                "Tipo":     b[0]["classification"]["abbr"],
                "Nombre":   b[0]["classification"]["name"],
                "Grupo":    b[0]["classification"]["group"],
                "Criterio": b[0]["classification"]["justification"],
            }
            for b in grouped
        ], use_container_width=True)

        tab1, tab2 = st.tabs([
            "📄 Por bloque consecutivo",
            "📦 Por tipo unificado"
        ])

        with tab1:
            st.caption("Un PDF por cada bloque consecutivo detectado.")
            files_by_block = generate_grouped_pdfs(reader, grouped)
            st.success(f"✅ {len(files_by_block)} bloque(s) generado(s)")

            for f in files_by_block:
                pages_label = (
                    f"{f['pages'][0]}–{f['pages'][-1]}"
                    if len(f['pages']) > 1
                    else str(f['pages'][0])
                )
                st.download_button(
                    label=f"⬇️ {f['filename']} — {f['name']} (págs. {pages_label})",
                    data=f["file"],
                    file_name=f["filename"],
                    mime="application/pdf",
                    key=f"block_{f['filename']}_{f['pages'][0]}",
                )

        with tab2:
            st.caption(
                "Todas las páginas del mismo tipo unidas en un solo PDF, "
                "sin importar si están en rangos distintos."
            )
            files_by_type = generate_merged_by_type(reader, results)
            st.success(f"✅ {len(files_by_type)} tipo(s) documental(es) generado(s)")

            for f in files_by_type:
                st.download_button(
                    label=(
                        f"⬇️ {f['filename']} — {f['name']}  \n"
                        f"Páginas incluidas: {f['pages_label']}"
                    ),
                    data=f["file"],
                    file_name=f["filename"],
                    mime="application/pdf",
                    key=f"type_{f['filename']}",
                )