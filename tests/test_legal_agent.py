"""
Tests unitaires pour l'agent juridique
"""
import pytest
import tempfile
from pathlib import Path

from src.agents.legal_agent import LegalAgent, PieceAdministrative, DossierAdministratif


class TestLegalAgent:
    def setup_method(self):
        self.agent = LegalAgent()
        self.temp_dir = Path(tempfile.mkdtemp())

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_mock_pdf(self, name: str, content: str) -> Path:
        """Crée un PDF factice pour test (texte simple)"""
        filepath = self.temp_dir / name
        # pdfplumber peut lire du texte simple écrit en binaire
        filepath.write_text(content, encoding='utf-8')
        return filepath

    def test_classify_dc1(self):
        text = "DC1 - Déclaration du candidat - Raison sociale: SARL Test - SIREN: 123456789 - Adresse: 1 rue Test"
        piece_type = self.agent._classify_piece(text, "dc1.pdf")
        assert piece_type == "DC1"

    def test_classify_dc2(self):
        text = "DC2 - Déclaration du candidat - Chiffre d'affaires: 500000 - Effectif: 10 - Références: Chantier A, Chantier B"
        piece_type = self.agent._classify_piece(text, "dc2.pdf")
        assert piece_type == "DC2"

    def test_classify_attestation_fiscale(self):
        text = "ATTESTATION FISCALE - Direction Générale des Finances Publiques - Certificat fiscal - Numéro fiscal: 12345678901 - Valide jusqu'au 31/12/2025"
        piece_type = self.agent._classify_piece(text, "attestation_fiscale.pdf")
        assert piece_type == "ATTESTATION_FISCALE"

    def test_classify_attestation_sociale(self):
        text = "ATTESTATION SOCIALE - URSSAF - Attestation de vigilance - Cotisations à jour - Valide au 31/12/2025"
        piece_type = self.agent._classify_piece(text, "attestation_sociale.pdf")
        assert piece_type == "ATTESTATION_SOCIALE"

    def test_classify_kbis(self):
        text = "EXTRAIT K BIS - RCS Paris - SIREN 123456789 - Forme juridique: SARL - Capital: 10000 - Activité: Construction"
        piece_type = self.agent._classify_piece(text, "kbis.pdf")
        assert piece_type == "KBIS"

    def test_classify_assurance(self):
        text = "ATTESTATION ASSURANCE RC DECENNALE - Numéro police: 12345 - Date effet: 01/01/2025 - Date échéance: 31/12/2025 - Montant garantie: 1500000"
        piece_type = self.agent._classify_piece(text, "assurance.pdf")
        assert piece_type == "ASSURANCE_RC_DECENNALE"

    def test_classify_sous_traitance(self):
        text = "DC3 - DÉCLARATION SOUS-TRAITANCE - Sous-traitant: SARL SousTrait - Objet: Terrassement - Montant: 50000"
        piece_type = self.agent._classify_piece(text, "dc3.pdf")
        assert piece_type == "DECLARATION_SOUS_TRAITANCE"

    def test_check_conformite_dc1_conforme(self):
        text = "DC1 - Raison sociale: SARL Test - SIREN: 123456789 - Adresse: 1 rue Test - Forme juridique: SARL - Capital: 10000"
        conforme, obs = self.agent._check_conformite_piece("DC1", text)
        assert conforme is True

    def test_check_conformite_dc1_non_conforme(self):
        text = "DC1 - Raison sociale: SARL Test"
        conforme, obs = self.agent._check_conformite_piece("DC1", text)
        assert conforme is False
        assert "manquants" in obs.lower()

    def test_compute_conformite_complete(self):
        # Créer dossier avec toutes pièces obligatoires
        pieces = []
        for ptype in DossierAdministratif.PIECES_OBLIGATOIRES:
            pieces.append(PieceAdministrative(nom=f"{ptype}.pdf", type_piece=ptype, presente=True, conforme=True))

        dossier = DossierAdministratif(candidat_nom="Test", pieces=pieces)
        # Appel méthode privée via analyse fictive
        self.agent.dossier = dossier
        self.agent._compute_conformite()

        assert dossier.complet is True
        assert dossier.score_conformite == 100.0

    def test_compute_conformite_incomplete(self):
        pieces = [
            PieceAdministrative(nom="dc1.pdf", type_piece="DC1", presente=True, conforme=True),
            PieceAdministrative(nom="dc2.pdf", type_piece="DC2", presente=True, conforme=True),
        ]
        dossier = DossierAdministratif(candidat_nom="Test", pieces=pieces)
        self.agent.dossier = dossier
        self.agent._compute_conformite()

        assert dossier.complet is False
        assert dossier.score_conformite < 100.0
        assert "manquantes" in dossier.resume.lower()

    def test_to_dataframe(self):
        pieces = [
            PieceAdministrative(nom="dc1.pdf", type_piece="DC1", presente=True, conforme=True, observations="OK"),
            PieceAdministrative(nom="attest_fiscale.pdf", type_piece="ATTESTATION_FISCALE", presente=True, conforme=False, observations="Date expirée"),
        ]
        dossier = DossierAdministratif(candidat_nom="Test", pieces=pieces)
        self.agent.dossier = dossier

        df = self.agent.to_dataframe()
        assert len(df) == 2
        assert 'Fichier' in df.columns
        assert 'Type' in df.columns
        assert 'Conforme' in df.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])