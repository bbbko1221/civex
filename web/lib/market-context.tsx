"use client";

import {createContext, useContext, useState, useCallback, useEffect} from "react";

export interface MarketNotice {
  id: string;
  reference: string;
  title: string;
  organisme: string;
  type: "Appel d'offres" | "Avis de préqualification" | "Avis de manifestation" | "Marché gré-à-gré";
  statut: "Ouvert" | "Clôturé" | "En cours d'évaluation" | "Attribué" | "Annulé";
  datePublication: string;
  dateLimite: string;
  montantEstime: number;
  secteur: string;
  lieu: string;
  description: string;
  documents: {nom: string; type: string; taille: string}[];
  estRetenu: boolean;
  estFavori: boolean;
}

export interface MarketStat {
  totalNotices: number;
  ouvertes: number;
  cloturees: number;
  attribuees: number;
  montantTotal: number;
  parSecteur: {secteur: string; count: number; montant: number}[];
  parType: {type: string; count: number}[];
}

interface MarketContextValue {
  notices: MarketNotice[];
  stats: MarketStat;
  isConnected: boolean;
  lastSync: string;
  isLoading: boolean;
  searchQuery: string;
  setSearchQuery: (q: string) => void;
  filterType: string;
  setFilterType: (t: string) => void;
  filterStatut: string;
  setFilterStatut: (s: string) => void;
  toggleFavori: (id: string) => void;
  marquerRetenu: (id: string) => void;
  sync: () => Promise<void>;
  filteredNotices: MarketNotice[];
}

const MarketContext = createContext<MarketContextValue | null>(null);

const STORAGE_KEY = "btp_market_data";

const demoNotices: MarketNotice[] = [
  {
    id: "m1",
    reference: "AMP-2026-0142",
    title: "Travaux d'aménagement de la RN12 - PK 12+000 à 18+500",
    organisme: "Ministère de l'Équipement et de l'Eau",
    type: "Appel d'offres",
    statut: "Ouvert",
    datePublication: "2026-08-15",
    dateLimite: "2026-09-28",
    montantEstime: 12500000,
    secteur: "Infrastructures routières",
    lieu: "Région de Sidi Ifni",
    description: "Travaux d'aménagement et de modernisation de la route nationale RN12 sur un linéaire de 6,5 km, incluant le terrassement, la chaussée et les ouvrages d'art.",
    documents: [
      {nom: "CCTP.pdf", type: "PDF", taille: "2.4 MB"},
      {nom: "CCAG.pdf", type: "PDF", taille: "1.1 MB"},
      {nom: "Plans.zip", type: "ZIP", taille: "15.8 MB"},
    ],
    estRetenu: false,
    estFavori: true,
  },
  {
    id: "m2",
    reference: "AMP-2026-0156",
    title: "Construction d'un pont sur oued Tiznit - RN13",
    organisme: "Ministère de l'Équipement et de l'Eau",
    type: "Appel d'offres",
    statut: "En cours d'évaluation",
    datePublication: "2026-07-20",
    dateLimite: "2026-08-30",
    montantEstime: 8200000,
    secteur: "Ouvrages d'art",
    lieu: "Région de Tiznit",
    description: "Construction d'un pont en béton armé de 45m de portée sur l'oued Tiznit dans le cadre de l'élargissement de la RN13.",
    documents: [
      {nom: "CCTP.pdf", type: "PDF", taille: "3.2 MB"},
      {nom: "Note_calcul.pdf", type: "PDF", taille: "1.8 MB"},
    ],
    estRetenu: true,
    estFavori: false,
  },
  {
    id: "m3",
    reference: "AMP-2026-0178",
    title: "Réhabilitation du réseau d'assainissement - Ville de Sidi Ifni",
    organisme: "Commune de Sidi Ifni",
    type: "Appel d'offres",
    statut: "Ouvert",
    datePublication: "2026-08-22",
    dateLimite: "2026-10-05",
    montantEstime: 4500000,
    secteur: "Assainissement",
    lieu: "Sidi Ifni",
    description: "Réhabilitation et extension du réseau d'assainissement pluvial et domestique sur 12 km, incluant la pose de canalisations et la construction de regards.",
    documents: [
      {nom: "CCTP.pdf", type: "PDF", taille: "1.9 MB"},
      {nom: "Plans_reseau.dwg", type: "DWG", taille: "8.4 MB"},
    ],
    estRetenu: false,
    estFavori: false,
  },
  {
    id: "m4",
    reference: "AMP-2026-0195",
    title: "Bitumage de routes provinciales - Province de Tiznit",
    organisme: "Conseil Provincial de Tiznit",
    type: "Appel d'offres",
    statut: "Clôturé",
    datePublication: "2026-06-10",
    dateLimite: "2026-07-25",
    montantEstime: 6800000,
    secteur: "Infrastructures routières",
    lieu: "Province de Tiznit",
    description: "Travaux de bitumage de 15 km de routes provinciales RP3421 et RP3425, incluant la préparation du support et l'application de l'enrobé.",
    documents: [
      {nom: "CCTP.pdf", type: "PDF", taille: "2.1 MB"},
    ],
    estRetenu: false,
    estFavori: false,
  },
  {
    id: "m5",
    reference: "AMP-2026-0201",
    title: "Étude et supervision des travaux RN12",
    organisme: "Ministère de l'Équipement et de l'Eau",
    type: "Avis de préqualification",
    statut: "Ouvert",
    datePublication: "2026-08-25",
    dateLimite: "2026-09-15",
    montantEstime: 1200000,
    secteur: "Études et supervision",
    lieu: "Région de Sidi Ifni",
    description: "Étude technique détaillée et supervision des travaux d'aménagement de la RN12 PK 12+000 à 18+500.",
    documents: [
      {nom: "Termes_reference.pdf", type: "PDF", taille: "1.5 MB"},
    ],
    estRetenu: false,
    estFavori: true,
  },
  {
    id: "m6",
    reference: "AMP-2026-0215",
    title: "Fourniture de signalisation routière - Programme national",
    organisme: "Agence Autoroutes du Maroc",
    type: "Avis de manifestation",
    statut: "Attribué",
    datePublication: "2026-05-15",
    dateLimite: "2026-06-30",
    montantEstime: 3200000,
    secteur: "Équipements routiers",
    lieu: "National",
    description: "Fourniture et installation de panneaux de signalisation routière sur 200 km du réseau autoroutier.",
    documents: [
      {nom: "Cahier_charges.pdf", type: "PDF", taille: "2.8 MB"},
    ],
    estRetenu: false,
    estFavori: false,
  },
  {
    id: "m7",
    reference: "AMP-2026-0228",
    title: "Aménagement d'un carrefour giratoire - Tiznit",
    organisme: "Commune de Tiznit",
    type: "Marché gré-à-gré",
    statut: "Annulé",
    datePublication: "2026-07-01",
    dateLimite: "2026-08-10",
    montantEstime: 1800000,
    secteur: "Aménagement urbain",
    lieu: "Tiznit",
    description: "Aménagement d'un carrefour giratoire au centre-ville de Tiznit avec espaces verts et éclairage public.",
    documents: [],
    estRetenu: false,
    estFavori: false,
  },
  {
    id: "m8",
    reference: "AMP-2026-0240",
    title: "Renforcement de la chaussée - RN101",
    organisme: "Ministère de l'Équipement et de l'Eau",
    type: "Appel d'offres",
    statut: "Ouvert",
    datePublication: "2026-08-27",
    dateLimite: "2026-10-10",
    montantEstime: 9500000,
    secteur: "Infrastructures routières",
    lieu: "Région de Guelmim",
    description: "Renforcement et reprofilage de la chaussée sur 22 km de la RN101, incluant le traitement des fissures et le rechargement.",
    documents: [
      {nom: "CCTP.pdf", type: "PDF", taille: "2.6 MB"},
      {nom: "Diagnostic.pdf", type: "PDF", taille: "4.2 MB"},
    ],
    estRetenu: false,
    estFavori: false,
  },
];

export function MarketProvider({children}: { children: React.ReactNode }) {
  const [notices, setNotices] = useState<MarketNotice[]>(demoNotices);
  const [isConnected, setIsConnected] = useState(true);
  const [lastSync, setLastSync] = useState("Il y a 15 min");
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [filterType, setFilterType] = useState("all");
  const [filterStatut, setFilterStatut] = useState("all");

  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored) as MarketNotice[];
        setNotices(parsed);
      }
    } catch {
      // ignore
    }
  }, []);

  const persist = useCallback((data: MarketNotice[]) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  }, []);

  const toggleFavori = useCallback((id: string) => {
    setNotices((prev) => {
      const next = prev.map((n) => n.id === id ? {...n, estFavori: !n.estFavori} : n);
      persist(next);
      return next;
    });
  }, [persist]);

  const marquerRetenu = useCallback((id: string) => {
    setNotices((prev) => {
      const next = prev.map((n) => n.id === id ? {...n, estRetenu: !n.estRetenu} : n);
      persist(next);
      return next;
    });
  }, [persist]);

  const sync = useCallback(async () => {
    setIsLoading(true);
    await new Promise((r) => setTimeout(r, 1500));
    setIsConnected(true);
    setLastSync("À l'instant");
    setIsLoading(false);
  }, []);

  const stats: MarketStat = {
    totalNotices: notices.length,
    ouvertes: notices.filter((n) => n.statut === "Ouvert").length,
    cloturees: notices.filter((n) => n.statut === "Clôturé").length,
    attribuees: notices.filter((n) => n.statut === "Attribué").length,
    montantTotal: notices.reduce((sum, n) => sum + n.montantEstime, 0),
    parSecteur: Object.entries(
      notices.reduce((acc, n) => {
        acc[n.secteur] = (acc[n.secteur] || 0) + 1;
        return acc;
      }, {} as Record<string, number>)
    ).map(([secteur, count]) => ({
      secteur,
      count,
      montant: notices.filter((n) => n.secteur === secteur).reduce((s, n) => s + n.montantEstime, 0),
    })),
    parType: Object.entries(
      notices.reduce((acc, n) => {
        acc[n.type] = (acc[n.type] || 0) + 1;
        return acc;
      }, {} as Record<string, number>)
    ).map(([type, count]) => ({type, count})),
  };

  const filteredNotices = notices.filter((notice) => {
    if (searchQuery && !notice.title.toLowerCase().includes(searchQuery.toLowerCase()) && !notice.reference.toLowerCase().includes(searchQuery.toLowerCase()) && !notice.organisme.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    if (filterType !== "all" && notice.type !== filterType) return false;
    if (filterStatut !== "all" && notice.statut !== filterStatut) return false;
    return true;
  });

  return (
    <MarketContext.Provider value={{
      notices, stats, isConnected, lastSync, isLoading,
      searchQuery, setSearchQuery, filterType, setFilterType,
      filterStatut, setFilterStatut, toggleFavori, marquerRetenu,
      sync, filteredNotices,
    }}>
      {children}
    </MarketContext.Provider>
  );
}

export function useMarket() {
  const context = useContext(MarketContext);
  if (!context) throw new Error("useMarket must be used within MarketProvider");
  return context;
}
