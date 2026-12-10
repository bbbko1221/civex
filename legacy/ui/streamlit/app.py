"""
Interface Streamlit - Cockpit HITL (Human-in-the-Loop)
Masterplan: Jalon 1 (CAO), Jalon 2 (Juridique), Jalon 3 (Financier)
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import zipfile
import io

from src.core.math_engine import MathematicalEngine, create_sample_bpde, create_sample_offer
from src.agents.legal_agent import LegalAgent
from src.core.config import settings


st.set_page_config(
    page_title="Assistant Ingénierie Publique",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    if 'math_engine' not in st.session_state:
        st.session_state.math_engine = MathematicalEngine()
    if 'legal_agent' not in st.session_state:
        st.session_state.legal_agent = LegalAgent()
    if 'fin_results' not in st.session_state:
        st.session_state.fin_results = None
    if 'legal_results' not in st.session_state:
        st.session_state.legal_results = None
    if 'bpde_file' not in st.session_state:
        st.session_state.bpde_file = None
    if 'offer_file' not in st.session_state:
        st.session_state.offer_file = None
    if 'dossier_admin_files' not in st.session_state:
        st.session_state.dossier_admin_files = []
    if 'validated_j2' not in st.session_state:
        st.session_state.validated_j2 = False
    if 'validated_j3' not in st.session_state:
        st.session_state.validated_j3 = False
    if 'val_notes_j2' not in st.session_state:
        st.session_state.val_notes_j2 = ""
    if 'val_notes_j3' not in st.session_state:
        st.session_state.val_notes_j3 = ""


def save_uploaded_file(uploaded_file, prefix: str) -> Path:
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    filepath = settings.upload_dir / f"{prefix}_{uploaded_file.name}"
    with open(filepath, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return filepath


def save_multiple_files(uploaded_files, prefix: str) -> list[Path]:
    paths = []
    for f in uploaded_files:
        paths.append(save_uploaded_file(f, prefix))
    return paths


def display_kpi_row(metrics: dict):
    cols = st.columns(len(metrics))
    for col, (label, value) in zip(cols, metrics.items()):
        col.metric(label, value)


def style_df(df: pd.DataFrame, status_col: str = 'Statut'):
    def highlight(row):
        statut = str(row.get(status_col, ''))
        if 'ERREUR' in statut or 'MANQUANT' in statut:
            return ['background-color: #ffcccc'] * len(row)
        elif 'ECART' in statut or 'NON_CONFORME' in statut:
            return ['background-color: #fff3cd'] * len(row)
        elif statut in ['CONFORME', 'OK', 'PRÉSENTE']:
            return ['background-color: #d4edda'] * len(row)
        return [''] * len(row)
    return df.style.apply(highlight, axis=1)


def validation_zone(jalon: str, key_suffix: str, notes_key: str, validated_key: str, export_func=None):
    st.divider()
    st.subheader(f"✅ Validation Human-in-the-Loop - {jalon}")
    st.warning("**Responsabilité ingénieur** : Vérifiez avant validation. Décision technique/juridique/financière sous votre responsabilité.")

    col1, col2 = st.columns([3, 1])
    with col1:
        st.session_state[notes_key] = st.text_area(
            "Observations / Justifications",
            value=st.session_state[notes_key],
            placeholder="Justifiez votre validation...",
            height=100,
            key=f"notes_{key_suffix}"
        )
    with col2:
        st.write("")
        st.write("")
        if st.button(f"✅ VALIDER {jalon}", type="primary", use_container_width=True, key=f"val_{key_suffix}"):
            st.session_state[validated_key] = True
            st.success(f"✅ {jalon} validé.")
            if export_func:
                export_func()

    if st.session_state[validated_key]:
        st.success(f"🟢 **{jalon} VALIDÉ** - Prêt pour le jalon suivant.")
    else:
        st.info(f"🟡 **{jalon} EN ATTENTE** - Cliquez VALIDER après vérification.")


def main():
    init_session_state()

    # Sidebar
    with st.sidebar:
        st.title("🏗️ Assistant Ingénierie")
        st.caption(f"v{settings.app_version} - Macro-HITL")
        st.divider()

        st.subheader("📋 Jalons")
        jalon = st.radio(
            "Sélectionner le jalon",
            ["🏗️ Jalon 1 - Conception/CAO (MCP)", "⚖️ Jalon 2 - Juridique/Administratif", "💰 Jalon 3 - Financier/BPDE"],
            index=2
        )

        st.divider()
        st.subheader("🛠️ Outils")
        if st.button("Générer BPDE exemple", use_container_width=True):
            create_sample_bpde(settings.upload_dir / "bpde_exemple.xlsx")
            st.success("BPDE créé")
        if st.button("Générer Offre exemple (erreurs)", use_container_width=True):
            create_sample_offer(settings.upload_dir / "offre_exemple.xlsx", with_errors=True)
            st.success("Offre créée")

        st.divider()
        st.subheader("⚙️ Paramètres")
        tolerance = st.number_input("Tolérance calcul (€)", value=0.01, step=0.01, format="%.2f")
        st.session_state.math_engine.tolerance = tolerance

    # Main - Routing par jalon
    if "Jalon 1" in jalon:
        render_jalon1_cao()
    elif "Jalon 2" in jalon:
        render_jalon2_juridique()
    else:
        render_jalon3_financier()


def render_jalon1_cao():
    st.title("🏗️ Jalon 1 - Conception & CAO (MCP AutoCAD/Covadis/Revit)")
    st.caption("Génération géométrique, import topographie, tracé réseaux - *Via serveurs MCP*")

    st.info("🚧 **En développement** - Nécessite configuration serveurs MCP (Model Context Protocol) pour AutoCAD/Covadis/Revit")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📐 Opérations Disponibles (via MCP)")
        ops = [
            "Importer points topographiques (X,Y,Z) → AutoCAD",
            "Tracer polylignes / alignements",
            "Générer profils en long / en travers",
            "Calculer cubatures (Covadis)",
            "Créer réseaux EU/EP/EA (Covadis)",
            "Exporter plans DWG/DXF/PDF",
            "Synchroniser avec Revit (IFC)"
        ]
        for op in ops:
            st.checkbox(op, disabled=True)

    with col2:
        st.subheader("🔧 Configuration MCP Requise")
        st.code("""
# Serveur MCP AutoCAD (Python + pyautocad/comtypes)
# Expose: add_line, add_polyline, add_text, get_entities, ...

# Serveur MCP Covadis
# Expose: calcul_cubature, tracer_reseau, profil_en_long, ...

# Serveur MCP Revit (pyRevit)
# Expose: create_wall, create_floor, export_ifc, ...
        """, language="python")

    st.divider()
    st.subheader("📤 Test Import Points Topographiques")
    topo_file = st.file_uploader("Fichier points (CSV: Numéro, X, Y, Z, Code)", type=['csv', 'txt'])
    if topo_file:
        df = pd.read_csv(topo_file)
        st.dataframe(df.head(10), use_container_width=True)
        st.info(f"{len(df)} points chargés. Prêt pour envoi vers MCP AutoCAD.")


def render_jalon2_juridique():
    st.title("⚖️ Jalon 2 - Analyse Juridique & Administrative")
    st.caption("OCR + Vérification pièces obligatoires (DC1, DC2, Attestations...) - Détection cachet/signature")

    # Upload dossier administratif
    st.header("1️⃣ Dossier Administratif Candidat")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📁 Pièces du dossier (PDF/Images)")
        admin_files = st.file_uploader(
            "Glissez-déposez toutes les pièces",
            type=['pdf', 'jpg', 'jpeg', 'png', 'tiff', 'tif'],
            accept_multiple_files=True,
            key="admin_uploader",
            help="DC1, DC2, Attestation fiscale, Attestation sociale, Kbis, Assurance RC Décennale, Déclaration sous-traitance..."
        )
        if admin_files:
            st.session_state.dossier_admin_files = save_multiple_files(admin_files, "admin")
            st.success(f"✅ {len(admin_files)} fichier(s) chargé(s)")

    with col2:
        st.subheader("👤 Identification Candidat")
        candidat_nom = st.text_input("Nom du candidat / Raison sociale", placeholder="Ex: SARL BTP Martin")

    # Analyse
    if st.session_state.dossier_admin_files:
        st.divider()
        st.header("2️⃣ Lancer l'Analyse Juridique")

        if st.button("🔍 ANALYSER DOSSIER", type="primary", use_container_width=True):
            with st.spinner("OCR + Classification + Vérification conformité..."):
                try:
                    # Créer dossier temporaire pour l'agent
                    import tempfile
                    with tempfile.TemporaryDirectory() as tmpdir:
                        tmp_path = Path(tmpdir)
                        for src in st.session_state.dossier_admin_files:
                            dst = tmp_path / src.name
                            dst.write_bytes(src.read_bytes())

                        st.session_state.legal_results = st.session_state.legal_agent.analyze_dossier(tmp_path, candidat_nom or "Candidat")
                    st.success("Analyse juridique terminée !")
                except Exception as e:
                    st.error(f"Erreur: {e}")

    # Résultats
    if st.session_state.legal_results:
        dossier = st.session_state.legal_results

        st.divider()
        st.header("3️⃣ Résultats - Conformité Administrative")

        # KPIs
        display_kpi_row({
            "Score Conformité": f"{dossier.score_conformite:.0f}%",
            "Pièces Obligatoires": f"{len([p for p in dossier.pieces if p.type_piece in dossier.PIECES_OBLIGATOIRES])} / {len(dossier.PIECES_OBLIGATOIRES)}",
            "Dossier Complet": "✅ OUI" if dossier.complet else "❌ NON",
            "Total Pièces": len(dossier.pieces)
        })

        st.info(dossier.resume)

        # Tableau détaillé
        st.subheader("📋 Détail par Pièce")
        df = dossier.to_dataframe()
        st.dataframe(style_df(df, 'Conforme'), use_container_width=True, hide_index=True)

        # Pièces manquantes
        presentes = {p.type_piece for p in dossier.pieces}
        manquantes = set(dossier.PIECES_OBLIGATOIRES) - presentes
        if manquantes:
            st.error(f"🚨 Pièces OBLIGATOIRES MANQUANTES: {', '.join(sorted(manquantes))}")

        # Validation HITL
        def export_legal():
            output = settings.output_dir / f"rapport_juridique_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Analyse_Pieces', index=False)
                pd.DataFrame([{"Score": dossier.score_conformite, "Complet": dossier.complet, "Resume": dossier.resume}]).to_excel(writer, sheet_name='Resume', index=False)
            st.info(f"📁 Rapport archivé: {output}")

        validation_zone("JALON 2 - JURIDIQUE", "j2", "val_notes_j2", "validated_j2", export_legal)

        # Export
        st.divider()
        if st.button("📥 Exporter Rapport Juridique", use_container_width=True):
            export_legal()
            st.success("Exporté !")


def render_jalon3_financier():
    st.title("💰 Jalon 3 - Analyse Financière (BPDE vs Offres)")
    st.caption("Recalcul avant-métrés, détection erreurs arithmétiques, application formule mieux-disant")

    # Upload
    st.header("1️⃣ Chargement Documents")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📄 BPDE Estimatif (Référence)")
        bpde_up = st.file_uploader("BPDE Excel", type=['xlsx', 'xls'], key="bpde_up")
        if bpde_up:
            st.session_state.bpde_file = save_uploaded_file(bpde_up, "bpde")
            st.success(f"✅ {bpde_up.name}")

    with col2:
        st.subheader("📄 Offre Candidat")
        offer_up = st.file_uploader("Offre Excel", type=['xlsx', 'xls'], key="offer_up")
        if offer_up:
            st.session_state.offer_file = save_uploaded_file(offer_up, "offer")
            st.success(f"✅ {offer_up.name}")

    # Analyse
    if st.session_state.bpde_file and st.session_state.offer_file:
        st.divider()
        st.header("2️⃣ Lancer l'Analyse Financière")

        if st.button("🔍 ANALYSER OFFRE", type="primary", use_container_width=True):
            with st.spinner("Recalcul lignes, détection écarts..."):
                try:
                    bpde_df = st.session_state.math_engine.load_bpde(st.session_state.bpde_file)
                    offer_df = st.session_state.math_engine.load_offer(st.session_state.offer_file)
                    st.session_state.fin_results = st.session_state.math_engine.compare(bpde_df, offer_df)
                    st.session_state.validated_j3 = False
                    st.success("Analyse financière terminée !")
                except Exception as e:
                    st.error(f"Erreur: {e}")

    # Résultats
    if st.session_state.fin_results:
        eng = st.session_state.math_engine

        st.divider()
        st.header("3️⃣ Résultats - Comparatif BPDE / Offre")

        display_kpi_row({
            "Total Estimé": f"{eng.summary.get('total_estime',0):,.2f} €",
            "Total Proposé": f"{eng.summary.get('total_propose',0):,.2f} €",
            "Écart Total": f"{eng.summary.get('ecart_total',0):,.2f} € ({eng.summary.get('ecart_total_pct',0):.2f}%)",
            "Total Recalculé": f"{eng.summary.get('total_recalcule',0):,.2f} €"
        })

        display_kpi_row({
            "✅ Conformes": eng.summary.get('conformes', 0),
            "⚠️ Écarts Qté": eng.summary.get('ecarts_quantite', 0),
            "💰 Écarts PU": eng.summary.get('ecarts_prix_unitaire', 0),
            "❌ Erreurs Calc.": eng.summary.get('erreurs_calcul', 0)
        })

        st.subheader("📋 Détail Ligne par Ligne")
        df = eng.to_dataframe()

        # Filtres
        c1, c2, c3 = st.columns(3)
        with c1:
            statuts = ['Tous'] + sorted(df['Statut'].unique().tolist())
            fs = st.selectbox("Statut", statuts, key="fs_j3")
        with c2:
            fe = st.checkbox("Erreurs/Écarts seulement", key="fe_j3")
        with c3:
            search = st.text_input("🔍 Recherche", key="search_j3")

        dff = df.copy()
        if fs != 'Tous': dff = dff[dff['Statut'] == fs]
        if fe: dff = dff[dff['Statut'] != 'CONFORME']
        if search: dff = dff[dff['Désignation'].str.contains(search, case=False, na=False)]

        st.dataframe(style_df(dff), use_container_width=True, hide_index=True, height=500)

        # Validation HITL
        def export_fin():
            output = settings.output_dir / f"rapport_financier_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            eng.export_excel(output)
            st.info(f"📁 Rapport archivé: {output}")

        validation_zone("JALON 3 - FINANCIER", "j3", "val_notes_j3", "validated_j3", export_fin)

        # Export
        st.divider()
        c1, c2 = st.columns(2)
        with c1:
            if st.button("📥 Exporter Excel", use_container_width=True):
                export_fin()
        with c2:
            csv = df.to_csv(index=False, sep=';', encoding='utf-8-sig')
            st.download_button("📥 Télécharger CSV", csv, f"analyse_fin_{pd.Timestamp.now().strftime('%Y%m%d')}.csv", "text/csv", use_container_width=True)


if __name__ == "__main__":
    main()