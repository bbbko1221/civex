"""
Agent Juriste - Étape 3 du Masterplan
OCR + Analyse des pièces administratives (DC1, DC2, attestations fiscales, etc.)
Utilise Tesseract OCR + LLM pour vérification conformité
"""
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path
import pandas as pd
import pdfplumber
import pytesseract
from PIL import Image
import io
from loguru import logger


@dataclass
class PieceAdministrative:
    """Une pièce du dossier administratif"""
    nom: str
    type_piece: str  # "DC1", "DC2", "ATTESTATION_FISCALE", "ATTESTATION_SOCIALE", "Kbis", "AUTRE"
    presente: bool = False
    conforme: bool = False
    observations: str = ""
    pages_analysees: int = 0
    cachet_detecte: bool = False
    signature_detectee: bool = False


@dataclass
class DossierAdministratif:
    """Dossier complet candidat"""
    candidat_nom: str
    pieces: list[PieceAdministrative] = field(default_factory=list)
    complet: bool = False
    score_conformite: float = 0.0
    resume: str = ""

    # Pièces obligatoires marchés publics (France)
    PIECES_OBLIGATOIRES = [
        "DC1", "DC2", "ATTESTATION_FISCALE", "ATTESTATION_SOCIALE",
        "KBIS", "ASSURANCE_RC_DECENNALE", "DECLARATION_SOUS_TRAITANCE"
    ]


class OCRProcessor:
    """Processeur OCR pour documents administratifs"""

    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extract_text_from_pdf(self, filepath: Path) -> tuple[str, int]:
        """Extrait le texte d'un PDF (texte natif + OCR si scan)"""
        full_text = ""
        page_count = 0

        with pdfplumber.open(filepath) as pdf:
            page_count = len(pdf.pages)
            for i, page in enumerate(pdf.pages):
                # Essayer extraction texte natif
                text = page.extract_text()
                if text and len(text.strip()) > 50:
                    full_text += f"\n--- PAGE {i+1} ---\n{text}"
                else:
                    # Fallback OCR sur image de la page
                    logger.info(f"Page {i+1}: texte natif insuffisant, OCR...")
                    im = page.to_image(resolution=300)
                    pil_img = im.original
                    ocr_text = pytesseract.image_to_string(pil_img, lang='fra+eng')
                    full_text += f"\n--- PAGE {i+1} (OCR) ---\n{ocr_text}"

        return full_text, page_count

    def extract_text_from_image(self, filepath: Path) -> str:
        """OCR direct sur image (JPG, PNG, TIFF)"""
        img = Image.open(filepath)
        return pytesseract.image_to_string(img, lang='fra+eng')

    def detect_cachet_signature(self, filepath: Path) -> tuple[bool, bool]:
        """Détection basique cachet/signature via OCR (mots-clés visuels)"""
        # Note: Pour détection réelle, utiliser GPT-4o Vision ou modèle CV dédié
        text = ""
        if filepath.suffix.lower() == '.pdf':
            text, _ = self.extract_text_from_pdf(filepath)
        else:
            text = self.extract_text_from_image(filepath)

        text_lower = text.lower()
        cachet_kw = ['cachet', 'sceau', 'timbre', 'stamp', 'seal']
        signature_kw = ['signature', 'signé', 'lu et approuvé', 'faire opposition']

        cachet = any(kw in text_lower for kw in cachet_kw)
        signature = any(kw in text_lower for kw in signature_kw)

        return cachet, signature


class LegalAgent:
    """
    Agent Juriste - Analyse conformité dossier administratif
    - OCR extraction
    - Classification pièces (DC1, DC2, Attestations...)
    - Vérification présence pièces obligatoires
    - Détection cachet/signature
    - Rapport de conformité
    """

    def __init__(self, tesseract_cmd: Optional[str] = None):
        self.ocr = OCRProcessor(tesseract_cmd)
        self.dossier: Optional[DossierAdministratif] = None

    def analyze_dossier(self, dossier_path: Path, candidat_nom: str = "Candidat") -> DossierAdministratif:
        """Analyse complète d'un dossier administratif"""
        logger.info(f"Analyse dossier: {dossier_path}")

        self.dossier = DossierAdministratif(candidat_nom=candidat_nom)

        # Lister tous les fichiers
        files = list(dossier_path.rglob("*")) if dossier_path.is_dir() else [dossier_path]
        files = [f for f in files if f.is_file() and f.suffix.lower() in ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.tif']]

        for filepath in files:
            piece = self._analyze_piece(filepath)
            self.dossier.pieces.append(piece)

        self._compute_conformite()
        return self.dossier

    def _analyze_piece(self, filepath: Path) -> PieceAdministrative:
        """Analyse une pièce individuelle"""
        logger.info(f"  Analyse pièce: {filepath.name}")

        # Extraction texte
        if filepath.suffix.lower() == '.pdf':
            text, pages = self.ocr.extract_text_from_pdf(filepath)
        else:
            text = self.ocr.extract_text_from_image(filepath)
            pages = 1

        # Classification type de pièce
        type_piece = self._classify_piece(text, filepath.name)

        # Détection cachet/signature
        cachet, signature = self.ocr.detect_cachet_signature(filepath)

        # Vérification basique conformité (mots-clés obligatoires)
        conforme, observations = self._check_conformite_piece(type_piece, text)

        return PieceAdministrative(
            nom=filepath.name,
            type_piece=type_piece,
            presente=True,
            conforme=conforme,
            observations=observations,
            pages_analysees=pages,
            cachet_detecte=cachet,
            signature_detectee=signature
        )

    def _classify_piece(self, text: str, filename: str) -> str:
        """Classifie le type de pièce par mots-clés"""
        text_lower = text.lower()
        filename_lower = filename.lower()

        patterns = {
            "DC1": ["dc1", "déclaration du candidat", "formulaire dc1", "identification candidat"],
            "DC2": ["dc2", "déclaration du candidat", "formulaire dc2", "chiffres d'affaires"],
            "ATTESTATION_FISCALE": ["attestation fiscale", "impôts", "direction générale des finances", "dgfip", "certificat fiscal"],
            "ATTESTATION_SOCIALE": ["attestation sociale", "urssaf", "sécurité sociale", "cotisations", "vigilance"],
            "KBIS": ["kbis", "extrait k", "registre du commerce", "rcs", "siren", "numéro d'identification"],
            "ASSURANCE_RC_DECENNALE": ["assurance", "responsabilité civile", "décennale", "rc décennale", "attestation assurance"],
            "DECLARATION_SOUS_TRAITANCE": ["sous-traitance", "déclaration sous-traitance", "dc3", "formulaire dc3"],
        }

        scores = {}
        for ptype, keywords in patterns.items():
            score = sum(1 for kw in keywords if kw in text_lower or kw in filename_lower)
            if score > 0:
                scores[ptype] = score

        if scores:
            return max(scores, key=scores.get)
        return "AUTRE"

    def _check_conformite_piece(self, type_piece: str, text: str) -> tuple[bool, str]:
        """Vérifications basiques par type de pièce"""
        text_lower = text.lower()
        observations = []

        checks = {
            "DC1": ["raison sociale", "siren", "adresse", "forme juridique", "capital"],
            "DC2": ["chiffre d'affaires", "effectif", "références", "années"],
            "ATTESTATION_FISCALE": ["valide", "date", "numéro fiscal", "dgfip"],
            "ATTESTATION_SOCIALE": ["valide", "date", "urssaf", "cotisations"],
            "KBIS": ["siren", "rcs", "date", "activité", "capital"],
            "ASSURANCE_RC_DECENNALE": ["numéro police", "date effet", "date échéance", "montant garantie"],
            "DECLARATION_SOUS_TRAITANCE": ["sous-traitant", "objet", "montant", "signature"],
        }

        required = checks.get(type_piece, [])
        found = sum(1 for kw in required if kw in text_lower)

        if required:
            conforme = found >= len(required) * 0.6  # 60% des mots-clés
            if not conforme:
                manquantes = [kw for kw in required if kw not in text_lower]
                observations.append(f"Mots-clés manquants: {', '.join(manquantes[:3])}")
        else:
            conforme = True
            observations.append("Type non standard - vérification manuelle requise")

        if not observations:
            observations.append("Conforme aux vérifications automatiques")

        return conforme, "; ".join(observations)

    def _compute_conformite(self):
        """Calcule le score global de conformité"""
        if not self.dossier:
            return

        obligatoires = set(self.dossier.PIECES_OBLIGATOIRES)
        presentes = {p.type_piece for p in self.dossier.pieces if p.type_piece in obligatoires}
        conformes = {p.type_piece for p in self.dossier.pieces if p.type_piece in obligatoires and p.conforme}

        self.dossier.complet = obligatoires.issubset(presentes)
        self.dossier.score_conformite = len(conformes) / len(obligatoires) * 100 if obligatoires else 0

        # Résumé textuel
        manquantes = obligatoires - presentes
        non_conformes = presentes - conformes

        resume_parts = [f"Dossier {self.dossier.candidat_nom}: "]
        if self.dossier.complet:
            resume_parts.append("Toutes pièces obligatoires présentes. ")
        else:
            resume_parts.append(f"Pièces manquantes: {', '.join(manquantes)}. ")

        if non_conformes:
            resume_parts.append(f"Pièces non conformes: {', '.join(non_conformes)}. ")

        resume_parts.append(f"Score conformité: {self.dossier.score_conformite:.0f}%")
        self.dossier.resume = "".join(resume_parts)

        logger.info(self.dossier.resume)

    def to_dataframe(self) -> pd.DataFrame:
        """Export pour affichage"""
        if not self.dossier:
            return pd.DataFrame()

        import pandas as pd
        data = []
        for p in self.dossier.pieces:
            data.append({
                "Fichier": p.nom,
                "Type": p.type_piece,
                "Présente": "✅" if p.presente else "❌",
                "Conforme": "✅" if p.conforme else "❌",
                "Pages": p.pages_analysees,
                "Cachet": "✅" if p.cachet_detecte else "❌",
                "Signature": "✅" if p.signature_detectee else "❌",
                "Observations": p.observations
            })
        return pd.DataFrame(data)


# Test rapide
if __name__ == "__main__":
    import pandas as pd
    agent = LegalAgent()
    # agent.analyze_dossier(Path("data/dossier_candidat"))
    print("Agent Juriste prêt. Utilisez analyze_dossier(path) sur un dossier de pièces.")