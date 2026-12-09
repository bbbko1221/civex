"""
Moteur Mathématique - Étape 1 du Masterplan
Comparateur BPDE (Bordereau des Prix Décomposés Estimatif) vs Offres candidats
Recalcul lignes, détection erreurs arithmétiques, application formule mieux-disant
"""
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path
import pandas as pd
import numpy as np
from loguru import logger


@dataclass
class BPDELine:
    """Une ligne du BPDE estimatif"""
    numero: str
    designation: str
    unite: str
    quantite_estimee: float
    prix_unitaire_estime: float
    montant_estime: float = field(init=False)

    def __post_init__(self):
        self.montant_estime = round(self.quantite_estimee * self.prix_unitaire_estime, 2)


@dataclass
class OfferLine:
    """Une ligne de l'offre candidat"""
    numero: str
    designation: str
    unite: str
    quantite_proposee: float
    prix_unitaire_propose: float
    montant_propose: float
    erreur_arithmetique: bool = field(default=False, init=False)
    montant_recalcule: float = field(init=False)

    def __post_init__(self):
        self.montant_recalcule = round(self.quantite_proposee * self.prix_unitaire_propose, 2)
        self.erreur_arithmetique = abs(self.montant_recalcule - self.montant_propose) > 0.01


@dataclass
class ComparisonResult:
    """Résultat de comparaison pour une ligne"""
    numero: str
    designation: str
    unite: str
    # BPDE
    qte_estimee: float
    pu_estime: float
    mt_estime: float
    # Offre
    qte_proposee: float
    pu_propose: float
    mt_propose: float
    mt_recalcule: float
    # Écarts
    ecart_qte: float
    ecart_pu: float
    ecart_mt: float
    ecart_pu_pct: float
    erreur_arithmetique: bool
    # Statut
    statut: str  # "CONFORME", "ECART_QTE", "ECART_PU", "ERREUR_CALCUL", "LIGNE_MANQUANTE", "LIGNE_SUPPLEMENTAIRE"


class MathematicalEngine:
    """
    Moteur de calcul pour l'analyse financière des offres
    - Recalcul des avant-métrés
    - Vérification arithmétique stricte
    - Application formule mieux-disant
    """

    def __init__(self, tolerance: float = 0.01):
        self.tolerance = tolerance
        self.results: list[ComparisonResult] = []
        self.summary = {}

    def _read_excel_sheet(self, filepath: str | Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Lit une feuille Excel et normalise les colonnes"""
        dfs = pd.read_excel(filepath, sheet_name=sheet_name or 0)
        if isinstance(dfs, dict):
            df = list(dfs.values())[0]
        else:
            df = dfs
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        return df

    def load_bpde(self, filepath: str | Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Charge le BPDE estimatif depuis Excel"""
        logger.info(f"Chargement BPDE: {filepath}")
        df = self._read_excel_sheet(filepath, sheet_name)
        required = ['numero', 'designation', 'unite', 'quantite', 'prix_unitaire', 'montant']
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Colonne manquante dans BPDE: {col}. Colonnes trouvées: {list(df.columns)}")
        return df

    def load_offer(self, filepath: str | Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Charge l'offre candidat depuis Excel"""
        logger.info(f"Chargement Offre: {filepath}")
        df = self._read_excel_sheet(filepath, sheet_name)
        required = ['numero', 'designation', 'unite', 'quantite', 'prix_unitaire', 'montant']
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Colonne manquante dans Offre: {col}. Colonnes trouvées: {list(df.columns)}")
        return df

    def compare(self, bpde_df: pd.DataFrame, offer_df: pd.DataFrame) -> list[ComparisonResult]:
        """Compare BPDE et Offre ligne par ligne"""
        self.results = []

        bpde_dict = {str(row['numero']).strip(): row for _, row in bpde_df.iterrows()}
        offer_dict = {str(row['numero']).strip(): row for _, row in offer_df.iterrows()}

        all_numeros = set(bpde_dict.keys()) | set(offer_dict.keys())

        for num in sorted(all_numeros, key=lambda x: (len(x), x)):
            bpde_row = bpde_dict.get(num)
            offer_row = offer_dict.get(num)

            if bpde_row is not None and offer_row is not None:
                result = self._compare_lines(num, bpde_row, offer_row)
            elif bpde_row is not None:
                result = ComparisonResult(
                    numero=num,
                    designation=bpde_row['designation'],
                    unite=bpde_row['unite'],
                    qte_estimee=float(bpde_row['quantite']),
                    pu_estime=float(bpde_row['prix_unitaire']),
                    mt_estime=float(bpde_row['montant']),
                    qte_proposee=0, pu_propose=0, mt_propose=0, mt_recalcule=0,
                    ecart_qte=0, ecart_pu=0, ecart_mt=0, ecart_pu_pct=0,
                    erreur_arithmetique=False,
                    statut="LIGNE_MANQUANTE_DANS_OFFRE"
                )
            else:
                # Une ligne supplémentaire doit être évaluée avec SES propres
                # valeurs : `result` n'existe pas encore pendant la construction.
                qte_o = float(offer_row['quantite'])
                pu_o = float(offer_row['prix_unitaire'])
                mt_o = float(offer_row['montant'])
                mt_recalc = round(qte_o * pu_o, 2)
                result = ComparisonResult(
                    numero=num,
                    designation=offer_row['designation'],
                    unite=offer_row['unite'],
                    qte_estimee=0, pu_estime=0, mt_estime=0,
                    qte_proposee=qte_o,
                    pu_propose=pu_o,
                    mt_propose=mt_o,
                    mt_recalcule=mt_recalc,
                    ecart_qte=0, ecart_pu=0, ecart_mt=0, ecart_pu_pct=0,
                    erreur_arithmetique=abs(mt_recalc - mt_o) > self.tolerance,
                    statut="LIGNE_SUPPLEMENTAIRE"
                )

            self.results.append(result)

        self._compute_summary()
        return self.results

    def _compare_lines(self, num: str, bpde_row: pd.Series, offer_row: pd.Series) -> ComparisonResult:
        qte_e = float(bpde_row['quantite'])
        pu_e = float(bpde_row['prix_unitaire'])
        mt_e = float(bpde_row['montant'])

        qte_o = float(offer_row['quantite'])
        pu_o = float(offer_row['prix_unitaire'])
        mt_o = float(offer_row['montant'])
        mt_recalc = round(qte_o * pu_o, 2)

        err_calc = abs(mt_recalc - mt_o) > self.tolerance

        ecart_qte = qte_o - qte_e
        ecart_pu = pu_o - pu_e
        ecart_mt = mt_o - mt_e
        ecart_pu_pct = (ecart_pu / pu_e * 100) if pu_e != 0 else 0

        if err_calc:
            statut = "ERREUR_CALCUL"
        elif abs(ecart_qte) > self.tolerance:
            statut = "ECART_QUANTITE"
        elif abs(ecart_pu_pct) > 0.01:
            statut = "ECART_PRIX_UNITAIRE"
        else:
            statut = "CONFORME"

        return ComparisonResult(
            numero=num,
            designation=bpde_row['designation'],
            unite=bpde_row['unite'],
            qte_estimee=qte_e, pu_estime=pu_e, mt_estime=mt_e,
            qte_proposee=qte_o, pu_propose=pu_o, mt_propose=mt_o, mt_recalcule=mt_recalc,
            ecart_qte=round(ecart_qte, 2), ecart_pu=round(ecart_pu, 2),
            ecart_mt=round(ecart_mt, 2), ecart_pu_pct=round(ecart_pu_pct, 2),
            erreur_arithmetique=err_calc, statut=statut
        )

    def _compute_summary(self):
        if not self.results:
            self.summary = {}
            return

        total_estime = sum(r.mt_estime for r in self.results)
        total_propose = sum(r.mt_propose for r in self.results)
        total_recalcule = sum(r.mt_recalcule for r in self.results)

        erreurs_calc = sum(1 for r in self.results if r.erreur_arithmetique)
        ecarts_qte = sum(1 for r in self.results if r.statut == "ECART_QUANTITE")
        ecarts_pu = sum(1 for r in self.results if r.statut == "ECART_PRIX_UNITAIRE")
        conformes = sum(1 for r in self.results if r.statut == "CONFORME")
        lignes_manquantes = sum(1 for r in self.results if "MANQUANTE" in r.statut)
        lignes_supp = sum(1 for r in self.results if r.statut == "LIGNE_SUPPLEMENTAIRE")

        self.summary = {
            "total_lignes": len(self.results),
            "total_estime": round(total_estime, 2),
            "total_propose": round(total_propose, 2),
            "total_recalcule": round(total_recalcule, 2),
            "ecart_total": round(total_propose - total_estime, 2),
            "ecart_total_pct": round((total_propose - total_estime) / total_estime * 100, 2) if total_estime else 0,
            "erreurs_calcul": erreurs_calc,
            "ecarts_quantite": ecarts_qte,
            "ecarts_prix_unitaire": ecarts_pu,
            "conformes": conformes,
            "lignes_manquantes": lignes_manquantes,
            "lignes_supplementaires": lignes_supp,
        }

    def to_dataframe(self) -> pd.DataFrame:
        """Exporte les résultats en DataFrame pour affichage/export"""
        if not self.results:
            return pd.DataFrame()

        data = []
        for r in self.results:
            data.append({
                "N°": r.numero,
                "Désignation": r.designation,
                "Unité": r.unite,
                "Qté Est.": r.qte_estimee,
                "PU Est.": r.pu_estime,
                "MT Est.": r.mt_estime,
                "Qté Prop.": r.qte_proposee,
                "PU Prop.": r.pu_propose,
                "MT Prop.": r.mt_propose,
                "MT Recalculé": r.mt_recalcule,
                "Écart Qté": r.ecart_qte,
                "Écart PU": r.ecart_pu,
                "Écart MT": r.ecart_mt,
                "Écart PU (%)": r.ecart_pu_pct,
                "Erreur Calc.": "ERREUR" if r.erreur_arithmetique else "OK",
                "Statut": r.statut
            })
        return pd.DataFrame(data)

    def export_excel(self, output_path: str | Path):
        """Exporte le rapport détaillé vers Excel"""
        df = self.to_dataframe()
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Analyse_Détailée', index=False)

            # Feuille Résumé
            summary_df = pd.DataFrame([self.summary])
            summary_df.to_excel(writer, sheet_name='Résumé', index=False)

            # Feuille Erreurs uniquement
            erreurs = df[df['Erreur Calc.'] == "ERREUR"]
            if not erreurs.empty:
                erreurs.to_excel(writer, sheet_name='Erreurs_Calcul', index=False)

            ecarts = df[df['Statut'].str.contains('ECART', na=False)]
            if not ecarts.empty:
                ecarts.to_excel(writer, sheet_name='Écarts_Quantité_Prix', index=False)

        logger.success(f"Rapport exporté: {output_path}")


def create_sample_bpde(output_path: str | Path):
    """Crée un BPDE exemple pour tester"""
    data = {
        'numero': ['1.1', '1.2', '1.3', '2.1', '2.2', '3.1'],
        'designation': [
            'Terrassement général', 'Fondation semelles', 'Dalle sur sol',
            'Élévation murs porteurs', 'Plancher étage', 'Couverture tuiles'
        ],
        'unite': ['m3', 'm3', 'm2', 'm2', 'm2', 'm2'],
        'quantite': [500, 120, 350, 480, 350, 380],
        'prix_unitaire': [45.00, 180.00, 65.00, 95.00, 110.00, 55.00],
        'montant': [22500, 21600, 22750, 45600, 38500, 20900]
    }
    df = pd.DataFrame(data)
    df.to_excel(output_path, index=False)
    logger.info(f"BPDE exemple créé: {output_path}")


def create_sample_offer(output_path: str | Path, with_errors: bool = True):
    """Crée une offre exemple pour tester"""
    if with_errors:
        # Avec erreurs volontaires pour tester la détection
        data = {
            'numero': ['1.1', '1.2', '1.3', '2.1', '2.2', '3.1', '3.2'],
            'designation': [
                'Terrassement général', 'Fondation semelles', 'Dalle sur sol',
                'Élévation murs porteurs', 'Plancher étage', 'Couverture tuiles',
                'Gouttières zinc'  # Ligne supplémentaire
            ],
            'unite': ['m3', 'm3', 'm2', 'm2', 'm2', 'm2', 'ml'],
            'quantite': [520, 120, 350, 480, 350, 380, 80],  # Qté modifiée 1.1
            'prix_unitaire': [44.50, 185.00, 65.00, 95.00, 108.00, 55.00, 35.00],  # PU modifiés
            'montant': [23140, 22200, 22750, 45600, 37800, 20900, 2800]  # 1.1: 520*44.5=23140 OK, 2.2: 350*108=37800 OK
        }
        # Introduire une erreur de calcul volontaire sur ligne 1.2: 120*185=22200 mais on met 22000
        data['montant'][1] = 22000
    else:
        data = {
            'numero': ['1.1', '1.2', '1.3', '2.1', '2.2', '3.1'],
            'designation': [
                'Terrassement général', 'Fondation semelles', 'Dalle sur sol',
                'Élévation murs porteurs', 'Plancher étage', 'Couverture tuiles'
            ],
            'unite': ['m3', 'm3', 'm2', 'm2', 'm2', 'm2'],
            'quantite': [500, 120, 350, 480, 350, 380],
            'prix_unitaire': [45.00, 180.00, 65.00, 95.00, 110.00, 55.00],
            'montant': [22500, 21600, 22750, 45600, 38500, 20900]
        }
    df = pd.DataFrame(data)
    df.to_excel(output_path, index=False)
    logger.info(f"Offre exemple créée: {output_path}")


if __name__ == "__main__":
    # Test rapide
    engine = MathematicalEngine()

    # Créer fichiers test
    create_sample_bpde("data/bpde_exemple.xlsx")
    create_sample_offer("data/offre_exemple.xlsx", with_errors=True)

    # Charger et comparer
    bpde = engine.load_bpde("data/bpde_exemple.xlsx")
    offer = engine.load_offer("data/offre_exemple.xlsx")
    results = engine.compare(bpde, offer)

    # Afficher
    df = engine.to_dataframe()
    print(df.to_string(index=False))
    print("\n--- RÉSUMÉ ---")
    for k, v in engine.summary.items():
        print(f"  {k}: {v}")

    # Exporter
    engine.export_excel("data/rapport_analyse.xlsx")