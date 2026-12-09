"""
Tests unitaires pour le moteur mathématique
"""
import pytest
import pandas as pd
from pathlib import Path
import tempfile

from src.core.math_engine import MathematicalEngine, BPDELine, OfferLine, ComparisonResult, create_sample_bpde, create_sample_offer


class TestMathematicalEngine:
    def setup_method(self):
        self.engine = MathematicalEngine(tolerance=0.01)
        self.temp_dir = Path(tempfile.mkdtemp())

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_test_files(self):
        bpde_path = self.temp_dir / "bpde.xlsx"
        offer_path = self.temp_dir / "offer.xlsx"
        create_sample_bpde(bpde_path)
        create_sample_offer(offer_path, with_errors=True)
        return bpde_path, offer_path

    def test_load_bpde(self):
        bpde_path, _ = self.create_test_files()
        df = self.engine.load_bpde(bpde_path)
        assert len(df) == 6
        assert 'numero' in df.columns
        assert 'montant' in df.columns

    def test_load_offer(self):
        _, offer_path = self.create_test_files()
        df = self.engine.load_offer(offer_path)
        assert len(df) == 7  # 6 + 1 ligne supplémentaire
        assert 'numero' in df.columns

    def test_compare_detects_calc_error(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        results = self.engine.compare(bpde_df, offer_df)

        # Ligne 1.2 a erreur calcul volontaire (120*185=22200 mais montant=22000)
        error_lines = [r for r in results if r.erreur_arithmetique]
        assert len(error_lines) >= 1
        assert any(r.numero == '1.2' for r in error_lines)

    def test_compare_detects_qty_gap(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        results = self.engine.compare(bpde_df, offer_df)

        # Ligne 1.1: qté 500 vs 520
        qty_gaps = [r for r in results if r.statut == 'ECART_QUANTITE']
        assert len(qty_gaps) >= 1
        assert any(r.numero == '1.1' for r in qty_gaps)

    def test_compare_detects_pu_gap(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        results = self.engine.compare(bpde_df, offer_df)

        # Ligne 2.2: PU 110 vs 108
        pu_gaps = [r for r in results if r.statut == 'ECART_PRIX_UNITAIRE']
        assert len(pu_gaps) >= 1
        assert any(r.numero == '2.2' for r in pu_gaps)

    def test_compare_detects_extra_line(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        results = self.engine.compare(bpde_df, offer_df)

        # Ligne 3.2 supplémentaire dans l'offre
        extra = [r for r in results if r.statut == 'LIGNE_SUPPLEMENTAIRE']
        assert len(extra) == 1
        assert extra[0].numero == '3.2'

    def test_summary_computation(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        self.engine.compare(bpde_df, offer_df)

        summary = self.engine.summary
        assert 'total_estime' in summary
        assert 'total_propose' in summary
        assert 'erreurs_calcul' in summary
        assert summary['erreurs_calcul'] >= 1
        assert summary['total_lignes'] == 7

    def test_export_excel(self):
        bpde_path, offer_path = self.create_test_files()
        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        self.engine.compare(bpde_df, offer_df)

        output_path = self.temp_dir / "rapport.xlsx"
        self.engine.export_excel(output_path)
        assert output_path.exists()

        # Vérifier feuilles
        xl = pd.ExcelFile(output_path)
        assert 'Analyse_Détailée' in xl.sheet_names
        assert 'Résumé' in xl.sheet_names
        assert 'Erreurs_Calcul' in xl.sheet_names
        assert 'Écarts_Quantité_Prix' in xl.sheet_names

    def test_conform_offer_no_errors(self):
        bpde_path = self.temp_dir / "bpde.xlsx"
        offer_path = self.temp_dir / "offer_conform.xlsx"
        create_sample_bpde(bpde_path)
        create_sample_offer(offer_path, with_errors=False)

        bpde_df = self.engine.load_bpde(bpde_path)
        offer_df = self.engine.load_offer(offer_path)
        results = self.engine.compare(bpde_df, offer_df)

        # Toutes conformes
        conformes = [r for r in results if r.statut == 'CONFORME']
        assert len(conformes) == 6
        assert self.engine.summary['erreurs_calcul'] == 0
        assert self.engine.summary['ecarts_quantite'] == 0
        assert self.engine.summary['ecarts_prix_unitaire'] == 0


    def test_compare_extra_line_first_does_not_reuse_previous_result(self):
        """Une ligne supplémentaire triée en premier ne doit pas lire un result périmé."""
        bpde = pd.DataFrame([{
            "numero": "1.1", "designation": "Terrassement", "unite": "m3",
            "quantite": 2.0, "prix_unitaire": 3.0, "montant": 6.0,
        }])
        offer = pd.DataFrame([{
            "numero": "0", "designation": "Ligne en trop", "unite": "m3",
            "quantite": 2.0, "prix_unitaire": 3.0, "montant": 6.0,
        }])
        results = self.engine.compare(bpde, offer)
        extra = [r for r in results if r.statut == "LIGNE_SUPPLEMENTAIRE"]
        assert len(extra) == 1
        assert extra[0].numero == "0"
        assert extra[0].mt_recalcule == 6.0
        assert extra[0].erreur_arithmetique is False

    def test_compare_extra_line_detects_its_own_arithmetic_error(self):
        """L'erreur arithmétique d'une ligne supplémentaire est la sienne, pas la précédente."""
        bpde = pd.DataFrame([{
            "numero": "1.1", "designation": "Terrassement", "unite": "m3",
            "quantite": 5.0, "prix_unitaire": 3.0, "montant": 15.0,
        }])
        offer = pd.DataFrame([
            {
                "numero": "1.1", "designation": "Terrassement", "unite": "m3",
                "quantite": 5.0, "prix_unitaire": 3.0, "montant": 15.0,
            },
            {
                "numero": "9.9", "designation": "Ligne en trop", "unite": "m3",
                "quantite": 2.0, "prix_unitaire": 3.0, "montant": 15.0,
            },
        ])
        results = self.engine.compare(bpde, offer)
        extra = [r for r in results if r.statut == "LIGNE_SUPPLEMENTAIRE"]
        assert len(extra) == 1
        assert extra[0].numero == "9.9"
        assert extra[0].erreur_arithmetique is True

    def test_offer_line_uses_its_own_montant_propose(self):
        line = OfferLine(
            numero="1.1", designation="Terrassement", unite="m3",
            quantite_proposee=2.0, prix_unitaire_propose=3.0, montant_propose=7.0,
        )
        assert line.montant_recalcule == 6.0
        assert line.erreur_arithmetique is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])