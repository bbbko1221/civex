"use client";

import {useEffect, useState} from "react";
import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {CheckCircle2, Circle, ChevronLeft, ChevronRight, X, MessageSquare, MessageSquareOff, Search, CheckCircle, ChevronDown, ChevronUp, Sparkles, AlertTriangle} from "lucide-react";
import {useProject} from "@/components/providers/project-provider";
import {useRouter} from "next/navigation";
import {DocumentSlot} from "@/components/workflow/document-slot";
import {AlignmentImport} from "@/components/workflow/alignment-import";
import {BpdeCompare} from "@/components/workflow/bpde-compare";
import {CpsGenerator} from "@/components/workflow/cps-generator";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

type ActionStatus = "not_started" | "in_progress" | "completed" | "verified";

type AnalysisResult = {
  status: "coherent" | "incoherent" | "partial";
  score: number;
  issues: string[];
  details: string[];
};

type StepAction = {
  id: string;
  title: string;
  description: string;
  status: ActionStatus;
  files: {name: string; type: string; size: string}[];
  notes: string;
  type?: "upload" | "constraint" | "objective" | "missing" | "standard";
  requiredDocs?: {id: string; label: string; type: string; status: "missing" | "generating" | "imported" | "generated" | "analyzing" | "conforme" | "conflict"; fileName?: string}[];
};

type Step = {
  num: string;
  label: string;
  title: string;
  description: string;
  status: string;
  service: string;
  responsable: string;
  mcps: string[];
  apis: string[];
  actions: StepAction[];
  nextStep?: string;
  prevStep?: string;
};

const steps: Record<string, Step> = {
  "etudes-preliminaires": {
    num: "1",
    label: "Études préliminaires",
    title: "Études préliminaires",
    description: "Collecte des données existantes, analyse des contraintes et définition des objectifs du projet.",
    status: "en_cours",
    service: "Direction",
    responsable: "Directeur / Chef de Projet",
    mcps: ["Fichiers & OS MCP"],
    apis: ["OCR/RAG API", "API Marchés Publics"],
    nextStep: "topographie",
    actions: [
      {
        id: "collecte",
        title: "Collecte de données",
        description: "Collecter tous les documents nécessaires : plans existants, tracés infrastructure, CPS, RC.",
        status: "in_progress",
        type: "upload",
        files: [
          {name: "plans_existants.pdf", type: "PDF", size: "2.4 MB"},
          {name: "trace_infra.dwg", type: "DWG", size: "1.8 MB"},
        ],
        notes: "Plans existants récupérés. Tracé infra en attente de validation.",
        requiredDocs: [
          {id: "trace", label: "Tracé infrastructure", type: "DWG/DXF", status: "imported", fileName: "trace_infra.dwg"},
          {id: "cps", label: "CPS (Cahier des Prescriptions Spéciales)", type: "PDF", status: "missing"},
          {id: "rc", label: "RC (Règlement de Consultation)", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "contraintes",
        title: "Contraintes réglementaires",
        description: "Identifier et documenter toutes les contraintes réglementaires.",
        status: "not_started",
        type: "constraint",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "contraintes-reglementaires", label: "Analyse des contraintes", type: "PDF/DOCX", status: "missing"},
        ],
      },
      {
        id: "objectifs",
        title: "Objectifs du projet",
        description: "Définir les objectifs du projet à partir du prompt semi-fini.",
        status: "not_started",
        type: "objective",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "objectifs-projet", label: "Fiche d'objectifs", type: "PDF/DOCX", status: "missing"},
        ],
      },
      {
        id: "documents-manquants",
        title: "Documents manquants",
        description: "Identifier les documents manquants ou à compléter.",
        status: "not_started",
        type: "missing",
        files: [],
        notes: "",
        requiredDocs: [],
      },
    ],
  },
  "topographie": {
    num: "2",
    label: "Topographie",
    title: "Topographie",
    description: "Réalisation des levés topographiques et traitement des données terrain.",
    status: "not_started",
    service: "Service Infra",
    responsable: "Technicien / Projeteur",
    mcps: ["AutoCAD / Civil 3D MCP", "Covadis MCP", "Fichiers & OS MCP"],
    apis: ["GeoTIFF API", "Point Cloud API"],
    prevStep: "etudes-preliminaires",
    nextStep: "trace-en-plan",
    actions: [
      {
        id: "import-fichiers",
        title: "Import des fichiers topographiques",
        description: "Importer les fichiers de points géomètres (.dxf, .csv, .txt) et les levés terrain.",
        status: "not_started",
        type: "upload",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-geodesique", label: "Rapport de repérage géodésique", type: "PDF", status: "missing"},
          {id: "fichier-points-bruts", label: "Fichier de points bruts", type: "TXT/CSV", status: "missing"},
        ],
      },
      {
        id: "traitement-points",
        title: "Traitement des points topographiques",
        description: "Traiter les points bruts, éliminer les aberrations et préparer le MNT.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-traitement", label: "Rapport de traitement", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "courbes-niveau",
        title: "Génération des courbes de niveau",
        description: "Générer le modèle numérique de terrain et les courbes de niveau.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "mnt-genere", label: "Modèle Numérique de Terrain", type: "DXF/DWG", status: "missing"},
        ],
      },
    ],
  },
  "trace-en-plan": {
    num: "3",
    label: "Tracé en plan",
    title: "Tracé en plan",
    description: "Définition du tracé routier en plan avec les différents axes et profils en travers.",
    status: "not_started",
    service: "Service Études",
    responsable: "Ingénieur d'Études",
    mcps: ["AutoCAD / Civil 3D MCP"],
    apis: ["Géométrie routière API", "Normes CCTP API"],
    prevStep: "topographie",
    nextStep: "profil-en-long",
    actions: [
      {
        id: "definition-axe",
        title: "Définition de l'axe du tracé",
        description: "Définir l'axe principal du tracé routier avec les points de passage.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "plan-trace", label: "Plan de tracé", type: "DWG/DXF", status: "missing"},
        ],
      },
      {
        id: "calcul-alignements",
        title: "Calcul des alignements",
        description: "Calculer les rayons de courbure, les alignements et les clothoïdes.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "note-calcul-alignements", label: "Note de calcul des alignements", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "profils-travers-type",
        title: "Génération des profils en travers type",
        description: "Générer les profils en travers type le long de l'axe.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "plan-profils-travers", label: "Plan des profils en travers", type: "DWG/DXF", status: "missing"},
        ],
      },
    ],
  },
  "profil-en-long": {
    num: "4",
    label: "Profil en long",
    title: "Profil en long",
    description: "Établissement du profil en long avec les pentes et les distances.",
    status: "not_started",
    service: "Service Études",
    responsable: "Ingénieur d'Études",
    mcps: ["AutoCAD / Civil 3D MCP", "Covadis MCP"],
    apis: ["Altimétrie API", "Calcul de pentes API"],
    prevStep: "trace-en-plan",
    nextStep: "profil-en-travers",
    actions: [
      {
        id: "definition-pentes",
        title: "Définition des pentes",
        description: "Définir les pentes du profil en long en respectant les normes.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "profil-long-genere", label: "Profil en long généré", type: "DWG/DXF", status: "missing"},
        ],
      },
      {
        id: "calcul-distances",
        title: "Calcul des distances",
        description: "Calculer les distances entre les points de changement de pente.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "note-calcul-profil", label: "Note de calcul profil", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "generation-profil",
        title: "Génération du profil en long",
        description: "Générer le profil en long graphique avec les altitudes et pentes.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "plan-profil-long", label: "Plan du profil en long", type: "DWG/DXF", status: "missing"},
        ],
      },
    ],
  },
  "profil-en-travers": {
    num: "5",
    label: "Profil en travers",
    title: "Profil en travers",
    description: "Définition du profil en travers type avec les largeurs de chaussée et les talus.",
    status: "not_started",
    service: "Service Études",
    responsable: "Ingénieur d'Études",
    mcps: ["AutoCAD / Civil 3D MCP"],
    apis: ["CCTP/Normes API", "Profils types API"],
    prevStep: "profil-en-long",
    nextStep: "cubatures-metres",
    actions: [
      {
        id: "largeur-chaussee",
        title: "Définition de la largeur de chaussée",
        description: "Définir la largeur de chaussée selon le type de route et le trafic.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "plan-profil-type", label: "Plan du profil type", type: "DWG/DXF", status: "missing"},
        ],
      },
      {
        id: "definition-talus",
        title: "Définition des talus",
        description: "Définir les pentes des talus selon la nature du terrain.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "note-calcul-talus", label: "Note de calcul des talus", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "generation-profil-travers",
        title: "Génération du profil en travers type",
        description: "Générer le profil en travers type avec tous les éléments.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "plan-profils-travers-type", label: "Plan des profils en travers type", type: "DWG/DXF", status: "missing"},
        ],
      },
    ],
  },
  "cubatures-metres": {
    num: "6",
    label: "Cubatures & Métrés",
    title: "Cubatures & Métrés",
    description: "Calcul des volumes de terrassement et établissement des métrés.",
    status: "not_started",
    service: "Service Infra",
    responsable: "Technicien / Projeteur",
    mcps: ["AutoCAD / Civil 3D MCP", "Covadis MCP", "Excel MCP"],
    apis: ["Calcul de volumes API", "BPU/DE API"],
    prevStep: "profil-en-travers",
    nextStep: "estimation-devis",
    actions: [
      {
        id: "calcul-cubatures",
        title: "Calcul des cubatures",
        description: "Calculer les volumes de déblais et remblais à partir du MNT et du profil.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "note-calcul-cubatures", label: "Note de calcul des cubatures", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "etablissement-metres",
        title: "Établissement des métrés",
        description: "Établir les métrés détaillés par section et par nature de travaux.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "metres-detailles", label: "Métrés détaillés", type: "XLSX", status: "missing"},
        ],
      },
      {
        id: "bordereau",
        title: "Génération du bordereau",
        description: "Générer le bordereau des quantités pour le DQE.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "bordereau-quantites", label: "Bordereau des quantités", type: "XLSX", status: "missing"},
        ],
      },
    ],
  },
  "estimation-devis": {
    num: "7",
    label: "Estimation & Devis",
    title: "Estimation & Devis",
    description: "Établissement de l'estimation financière et du devis quantitatif.",
    status: "not_started",
    service: "Service Marché",
    responsable: "Chef de Projet / Service Marché",
    mcps: ["Excel MCP", "Fichiers & OS MCP"],
    apis: ["Estimation API", "BPU API", "API Marchés Publics"],
    prevStep: "cubatures-metres",
    nextStep: "appel-d-offres",
    actions: [
      {
        id: "estimation-couts",
        title: "Estimation des coûts",
        description: "Estimer les coûts de chaque poste en fonction des quantités et prix unitaires.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "estimation-financiere", label: "Estimation financière", type: "XLSX", status: "missing"},
        ],
      },
      {
        id: "consultation-marche",
        title: "Consultation des prix du marché",
        description: "Se connecter au portail des marchés publics pour consulter les prix de référence et les marchés similaires.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-prix-marche", label: "Rapport de prix du marché", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "etablissement-devis",
        title: "Établissement du devis",
        description: "Établir le devis quantitatif estimatif complet.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "dqe", label: "Devis Quantitatif Estimatif", type: "XLSX", status: "missing"},
        ],
      },
      {
        id: "validation-budget",
        title: "Validation du budget",
        description: "Valider le budget auprès de la direction et ajuster les marges.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "budget-valide", label: "Budget validé", type: "PDF", status: "missing"},
        ],
      },
    ],
  },
  "appel-d-offres": {
    num: "8",
    label: "Appel d'offres",
    title: "Appel d'offres",
    description: "Préparation, lancement et suivi de l'appel d'offres sur le portail des marchés publics.",
    status: "not_started",
    service: "Service Marché",
    responsable: "Service Marché",
    mcps: ["Fichiers & OS MCP", "Excel MCP"],
    apis: ["API Marchés Publics", "Signature électronique API"],
    prevStep: "estimation-devis",
    nextStep: "execution-suivi",
    actions: [
      {
        id: "redaction-cctp",
        title: "Rédiger le CCTP",
        description: "Rédiger le Cahier des Clauses Techniques Particulières complet.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "cctp-final", label: "CCTP final", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "connexion-amp",
        title: "Connexion au portail AMP",
        description: "Se connecter au portail des marchés publics (www.marches.gov.ma) et vérifier les identifiants.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "accuse-connexion", label: "Accusé de connexion AMP", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "publication-ao",
        title: "Publication de l'avis d'appel d'offres",
        description: "Publier l'avis d'appel d'offres sur le portail AMP avec tous les documents joints (CCTP, CCAG, plans).",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "avis-publie", label: "Avis de publication", type: "PDF", status: "missing"},
          {id: "recu-depot", label: "Reçu de dépôt AMP", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "suivi-consultation",
        title: "Suivi des consultations",
        description: "Suivre les consultations des entreprises, répondre aux questions et publier les additums si nécessaire.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "registre-questions", label: "Registre des questions/réponses", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "ouverture-offres",
        title: "Ouverture des plis",
        description: "Procéder à l'ouverture des plis dans les délais réglementaires et écarter les offres irrecevables.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "pv-ouverture", label: "PV d'ouverture des plis", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "analyse-offres",
        title: "Analyse des offres",
        description: "Analyser les offres reçues des entreprises soumissionnaires (conformité technique et financier).",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-analyse", label: "Rapport d'analyse des offres", type: "PDF", status: "missing"},
          {id: "tableau-comparatif", label: "Tableau comparatif des offres", type: "XLSX", status: "missing"},
        ],
      },
      {
        id: "attribution-marche",
        title: "Attribution du marché",
        description: "Attribuer le marché à l'offre la plus disante et publier le résultat sur le portail AMP.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "proposition-attribution", label: "Proposition d'attribution", type: "PDF", status: "missing"},
          {id: "resultat-amp", label: "Avis de résultat AMP", type: "PDF", status: "missing"},
        ],
      },
    ],
  },
  "execution-suivi": {
    num: "9",
    label: "Exécution & Suivi",
    title: "Exécution & Suivi",
    description: "Suivi de l'exécution des travaux, contrôle qualité et gestion des avenants sur le portail marché.",
    status: "not_started",
    service: "Service Infra",
    responsable: "Chef de Projet / Technicien",
    mcps: ["AutoCAD / Civil 3D MCP", "Fichiers & OS MCP"],
    apis: ["Suivi GPS API", "DOE API", "API Marchés Publics"],
    prevStep: "appel-d-offres",
    nextStep: "reception-cloture",
    actions: [
      {
        id: "planification-travaux",
        title: "Planification des travaux",
        description: "Planifier les travaux par phase et par lot.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "planning-travaux", label: "Planning des travaux", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "suivi-avancement",
        title: "Suivi de l'avancement",
        description: "Suivre l'avancement physique et financier des travaux.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "fiche-suivi", label: "Fiche de suivi d'avancement", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "controle-qualite",
        title: "Contrôle qualité",
        description: "Contrôler la qualité des travaux et la conformité aux normes.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-controle", label: "Rapport de contrôle qualité", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "gestion-avenants",
        title: "Gestion des avenants marché",
        description: "Gérer les avenants et modifications de marché sur le portail AMP (délais, montants, périmètre).",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "avenant-signe", label: "Avenant signé", type: "PDF", status: "missing"},
          {id: "publication-avenant", label: "Publication avenant AMP", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "suivi-paiements",
        title: "Suivi des paiements",
        description: "Suivre les situations de travaux et les paiements sur le portail des marchés publics.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "situation-travaux", label: "Situation de travaux", type: "XLSX", status: "missing"},
          {id: "attestation-paiement", label: "Attestation de paiement", type: "PDF", status: "missing"},
        ],
      },
    ],
  },
  "reception-cloture": {
    num: "10",
    label: "Réception & Clôture",
    title: "Réception & Clôture",
    description: "Réception des travaux, clôture administrative et clôture du marché sur le portail AMP.",
    status: "not_started",
    service: "Direction",
    responsable: "Directeur / CEO",
    mcps: ["Excel MCP", "Fichiers & OS MCP"],
    apis: ["DOE API", "Réception API", "Facturation API", "API Marchés Publics"],
    prevStep: "execution-suivi",
    actions: [
      {
        id: "organisation-reception",
        title: "Organisation de la réception",
        description: "Organiser la réception provisoire et définitive des travaux.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "pv-reception-provisoire", label: "PV de réception provisoire", type: "PDF", status: "missing"},
          {id: "pv-reception-definitive", label: "PV de réception définitive", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "verification-conformite",
        title: "Vérification de la conformité",
        description: "Vérifier la conformité des travaux aux règles de l'art et au CCTP.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "rapport-conformite", label: "Rapport de conformité", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "decompte-general",
        title: "Décompte général et définitif",
        description: "Établir le décompte général et définitif (DGD) et le publier sur le portail AMP.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "dgd", label: "Décompte général définitif", type: "PDF", status: "missing"},
          {id: "publication-dgd", label: "Publication DGD AMP", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "cloture-marche",
        title: "Clôture du marché sur AMP",
        description: "Clôturer formellement le marché sur le portail des marchés publics et archiver les documents.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "attestation-cloture", label: "Attestation de clôture", type: "PDF", status: "missing"},
          {id: "recu-cloture-amp", label: "Reçu de clôture AMP", type: "PDF", status: "missing"},
        ],
      },
      {
        id: "bilan-projet",
        title: "Bilan du projet",
        description: "Rédiger le bilan final du projet (technique, financier, délais) et archiver le dossier complet.",
        status: "not_started",
        type: "standard",
        files: [],
        notes: "",
        requiredDocs: [
          {id: "bilan-projet", label: "Bilan du projet", type: "PDF", status: "missing"},
          {id: "dossier-archive", label: "Dossier d'archive complet", type: "ZIP", status: "missing"},
        ],
      },
    ],
  },
};

const statusConfig: Record<ActionStatus, {label: string; variant: "default" | "success" | "warning" | "purple"; icon: React.ReactNode}> = {
  not_started: {label: "Non démarré", variant: "default", icon: <Circle className="h-4 w-4"/>},
  in_progress: {label: "En cours", variant: "warning", icon: <Circle className="h-4 w-4 text-warning"/>},
  completed: {label: "Complété", variant: "purple", icon: <CheckCircle2 className="h-4 w-4"/>},
  verified: {label: "Vérifié", variant: "success", icon: <CheckCircle2 className="h-4 w-4 text-success"/>},
};

const statusOrder: ActionStatus[] = ["not_started", "in_progress", "completed", "verified"];

export default function WorkflowStepPage({params}: { params: { slug: string } }) {
  const step = steps[params.slug];
  const {currentProject} = useProject();
  const router = useRouter();
  const [actions, setActions] = useState<StepAction[]>(step?.actions || []);
  const [expandedNotes, setExpandedNotes] = useState<Record<string, boolean>>({});
  const [expandedCards, setExpandedCards] = useState<Record<string, boolean>>({});
  const [analyses, setAnalyses] = useState<Record<string, AnalysisResult | null>>({});
  const [analyzing, setAnalyzing] = useState<Record<string, boolean>>({});
  const [docStatuses, setDocStatuses] = useState<Record<string, Record<string, "missing" | "generating" | "imported" | "generated" | "analyzing" | "conforme" | "conflict">>>({});
  const [notice, setNotice] = useState<string | null>(null);

  // Les états sont indexés par action : ils doivent repartir de zéro quand on
  // change d'étape, sinon les notes/analyses de l'étape précédente persistent.
  useEffect(() => {
    setActions(steps[params.slug]?.actions ?? []);
    setExpandedNotes({});
    setExpandedCards({});
    setAnalyses({});
    setAnalyzing({});
    setDocStatuses({});
  }, [params.slug]);

  if (!step) {
    return (
      <div className="flex h-screen flex-col">
        <div className="border-b border-border bg-surface px-6 py-3">
          <h1 className="text-lg font-semibold">Étape non trouvée</h1>
        </div>
      </div>
    );
  }

  const projectName = currentProject?.metadata.nom ?? "Projet";

  const updateAction = (actionId: string, updates: Partial<StepAction>) => {
    setActions((prev) => prev.map((action) => (action.id === actionId ? {...action, ...updates} : action)));
  };

  const advanceStatus = (actionId: string) => {
    setActions((prev) => prev.map((action) => {
      if (action.id !== actionId) return action;
      const currentIdx = statusOrder.indexOf(action.status);
      if (currentIdx < statusOrder.length - 1) return {...action, status: statusOrder[currentIdx + 1]};
      return action;
    }));
  };

  const removeFile = (actionId: string, fileIdx: number) => {
    setActions((prev) => prev.map((action) => {
      if (action.id !== actionId) return action;
      const newFiles = action.files.filter((_, idx) => idx !== fileIdx);
      return {...action, files: newFiles};
    }));
  };

  const handleAnalyze = (actionId: string) => {
    setAnalyzing((prev) => ({...prev, [actionId]: true}));
    setTimeout(() => {
      const action = actions.find((a) => a.id === actionId);
      if (action) {
        const result = {status: "coherent" as const, score: 85 + Math.floor(Math.random() * 15), issues: [], details: ["Analyse terminée"]};
        setAnalyses((prev) => ({...prev, [actionId]: result}));
      }
      setAnalyzing((prev) => ({...prev, [actionId]: false}));
    }, 800);
  };

  const getDocStatus = (actionId: string, docId: string, action: StepAction) => {
    return docStatuses[actionId]?.[docId] || action.requiredDocs?.find((d) => d.id === docId)?.status || "missing";
  };

  const handleImportDoc = (actionId: string, docId: string) => {
    setNotice(`Import du document « ${docId} » : sélectionnez un fichier.`);
  };

  const handleImportFile = async (
    actionId: string,
    doc: {id: string; label: string},
    file: File,
  ) => {
    const projectKey = currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
    const numericProject = /^\d+$/.test(String(projectKey));
    if (!numericProject) {
      setNotice("Sélectionnez un projet relié à la base pour importer une pièce.");
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/api/projects/${projectKey}/steps/${params.slug}/documents`,
        {
          method: "POST",
          credentials: "include",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({
            requirement_key: doc.id,
            filename: file.name,
            label: doc.label,
          }),
        },
      );
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Import impossible");
      setDocStatuses((prev) => ({
        ...prev,
        [actionId]: {...(prev[actionId] || {}), [doc.id]: "imported"},
      }));
      setNotice(`Pièce importée : ${file.name}`);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Import impossible");
    }
  };

  const handleGenerateDoc = (actionId: string, docId: string) => {
    setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [docId]: "generating"}}));
    setTimeout(() => {
      setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [docId]: "generated"}}));
    }, 2000);
  };

  const handleGenerateAllMissing = (actionId: string, action: StepAction) => {
    const missingDocs = action.requiredDocs?.filter((d) => getDocStatus(actionId, d.id, action) === "missing") || [];
    if (missingDocs.length === 0) return;
    missingDocs.forEach((doc) => {
      setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [doc.id]: "generating"}}));
      setTimeout(() => {
        setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [doc.id]: "generated"}}));
      }, 2000 + Math.random() * 1000);
    });
  };

  const handleAnalyzeConcordance = (actionId: string, docId: string) => {
    setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [docId]: "analyzing"}}));
    setTimeout(() => {
      const isConforme = Math.random() > 0.3;
      setDocStatuses((prev) => ({...prev, [actionId]: {...(prev[actionId] || {}), [docId]: isConforme ? "conforme" : "conflict"}}));
    }, 2500);
  };

  const handleAnalyzeAll = (actionId: string) => {
    const action = actions.find((a) => a.id === actionId);
    if (!action) return;
    const filledDocs = action.requiredDocs?.filter((d) => {
      const status = getDocStatus(actionId, d.id, action);
      return status === "imported" || status === "generated";
    }) || [];
    filledDocs.forEach((doc) => handleAnalyzeConcordance(actionId, doc.id));
  };

  const allVerified = actions.every((action) => action.status === "verified");
  const completedCount = actions.filter((action) => action.status === "verified" || action.status === "completed").length;
  const totalActions = actions.length;

  const toggleCard = (actionId: string) => {
    setExpandedCards((prev) => ({...prev, [actionId]: !prev[actionId]}));
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-surface-elevated text-sm font-bold text-muted-foreground">{step.num}</span>
            <div>
              <h1 className="text-lg font-semibold">{step.title}</h1>
              <p className="text-xs text-muted-foreground">{projectName}</p>
            </div>
          </div>
          <Badge variant={step.service.includes("Marché") ? "cyan" : step.service.includes("Études") ? "success" : step.service.includes("Infra") ? "warning" : "purple"}>{step.service}</Badge>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        {notice && (
          <div role="status" className="mb-4 flex items-center justify-between rounded-md border border-border bg-surface-elevated px-3 py-2 text-xs text-muted-foreground">
            <span>{notice}</span>
            <button type="button" onClick={() => setNotice(null)} className="ms-3 text-muted-foreground hover:text-foreground">Fermer</button>
          </div>
        )}
        <div className="space-y-6">
          <Card className="border-border bg-surface">
            <CardHeader><CardTitle>Description</CardTitle></CardHeader>
            <CardContent><p className="text-sm text-muted-foreground">{step.description}</p></CardContent>
          </Card>

          {params.slug === "trace-en-plan" && <AlignmentImport />}
          {params.slug === "appel-d-offres" && (
            <>
              <BpdeCompare />
              <CpsGenerator />
            </>
          )}

          <div className="space-y-4">
            {actions.map((action) => {
              const statusInfo = statusConfig[action.status];
              const isVerified = action.status === "verified";
              const isAnalyzing = analyzing[action.id];
              const analysis = analyses[action.id];
              const analysisStatus = analysis ? {label: "Cohérent", color: "text-success", bg: "bg-success/10", border: "border-success/30", icon: <CheckCircle className="h-4 w-4 text-success"/>} : null;
              const showNotes = expandedNotes[action.id] || action.notes.length > 0;
              const isExpanded = expandedCards[action.id] !== false;

              return (
                <Card key={action.id} className={"border-border bg-surface " + (isVerified ? "border-success/50" : "")}>
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <button type="button" onClick={() => toggleCard(action.id)} className="text-muted-foreground hover:text-foreground">
                          {isExpanded ? <ChevronUp className="h-4 w-4"/> : <ChevronDown className="h-4 w-4"/>}
                        </button>
                        <span className="text-muted-foreground">{statusInfo.icon}</span>
                        <CardTitle className="text-sm">{action.title}</CardTitle>
                      </div>
                      <Badge variant={statusInfo.variant}>{statusInfo.label}</Badge>
                    </div>
                  </CardHeader>
                  {isExpanded && (
                    <CardContent className="space-y-3 pt-0">
                      <p className="text-xs text-muted-foreground">{action.description}</p>
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-medium text-muted-foreground">Documents requis ({action.requiredDocs?.length || 0})</span>
                          <div className="flex items-center gap-1">
                            <Button variant="ghost" size="sm" className="h-6 text-xs" onClick={() => handleAnalyzeAll(action.id)} disabled={isAnalyzing} title="Analyser tout"><Search className="h-3 w-3 mr-1"/>Analyser tout</Button>
                            <Button variant="ghost" size="sm" className="h-6 text-xs" onClick={() => handleGenerateAllMissing(action.id, action)} disabled={isAnalyzing} title="Générer les manquants"><Sparkles className="h-3 w-3 mr-1"/>Générer les manquants</Button>
                          </div>
                        </div>
                        {action.requiredDocs && action.requiredDocs.length > 0 ? (
                          <div className="space-y-1">
                            {action.requiredDocs.map((doc) => (
                              <DocumentSlot
                                key={doc.id}
                                doc={{...doc, status: getDocStatus(action.id, doc.id, action)}}
                                onImport={() => handleImportDoc(action.id, doc.id)}
                                onImportFile={(file) => handleImportFile(action.id, doc, file)}
                                onGenerate={() => handleGenerateDoc(action.id, doc.id)}
                                onAnalyze={() => handleAnalyzeConcordance(action.id, doc.id)}
                                onView={() => setNotice(`Aperçu : ${doc.label}`)}
                                onReplace={() => handleImportDoc(action.id, doc.id)}
                                onViewReport={() => setNotice(`Rapport : ${doc.label}`)}
                              />
                            ))}
                          </div>
                        ) : (
                          <p className="text-xs text-muted-foreground">Aucun document requis</p>
                        )}
                      </div>
                      <div className="space-y-1">
                        <button type="button" onClick={() => setExpandedNotes((prev) => ({...prev, [action.id]: !prev[action.id]}))} className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
                          {showNotes ? <MessageSquareOff className="h-3.5 w-3.5"/> : <MessageSquare className="h-3.5 w-3.5"/>}
                          {showNotes ? "Masquer les notes" : "Ajouter une note"}
                        </button>
                        {showNotes && (
                          <textarea className="flex min-h-[60px] w-full rounded-md border border-border bg-transparent px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring" placeholder="Ajouter une note..." value={action.notes} onChange={(e) => updateAction(action.id, {notes: e.target.value})} />
                        )}
                      </div>
                      <div className="flex items-center gap-2 pt-2 border-t border-border">
                        <Button size="sm" className="h-7 text-xs flex-1" onClick={() => advanceStatus(action.id)} disabled={isVerified}>
                          {isVerified ? "Vérifié" : "Avancer le statut"}
                        </Button>
                      </div>
                    </CardContent>
                  )}
                </Card>
              );
            })}
          </div>

          <div className="space-y-3 pt-4">
            {!allVerified && (
              <div className="flex items-center gap-2 rounded-md border border-warning/30 bg-warning/10 p-2 text-xs text-warning">
                <AlertTriangle className="h-4 w-4 shrink-0"/>
                <span>Complétez et vérifiez toutes les actions pour passer à l&apos;étape suivante.</span>
              </div>
            )}
            <div className="flex items-center justify-between">
              {step.prevStep ? (
                <Button variant="outline" className="gap-2" onClick={() => router.push("/workflow/etape/" + step.prevStep)}><ChevronLeft className="h-4 w-4"/>Étape précédente</Button>
              ) : (<div />)}
              {step.nextStep && (
                <Button disabled={!allVerified} className="gap-2" onClick={() => router.push("/workflow/etape/" + step.nextStep)}>Étape suivante<ChevronRight className="h-4 w-4"/></Button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}