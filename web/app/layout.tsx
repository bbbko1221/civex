/* eslint-disable @next/next/no-page-custom-font -- polices chargées au niveau du layout racine (App Router) */
import type {Metadata} from "next";
import "./globals.css";
import {AuthProvider} from "@/lib/auth-context";
import {ProjectProvider} from "@/components/providers/project-provider";
import {SettingsProvider} from "@/lib/settings-context";
import {ActivityProvider} from "@/lib/activity-context";
import {DatabaseProvider} from "@/lib/database-context";
import {MarketProvider} from "@/lib/market-context";
import {ThemeApplicator} from "@/components/providers/theme-applicator";

export const metadata: Metadata = {
  title: "CIVEX — Pilotage des projets routiers",
  description: "Plateforme de pilotage des projets d'infrastructure routière",
};

// Applique thème et langue avant le premier rendu pour éviter tout clignotement.
const themeBootstrap = `
(function () {
  try {
    var s = JSON.parse(localStorage.getItem('btp_app_settings') || '{}');
    var theme = s.theme || 'dark';
    var dark = theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
    var r = document.documentElement;
    r.classList.toggle('light', !dark);
    r.classList.toggle('dark', dark);
    r.dataset.theme = dark ? 'dark' : 'light';
    var lang = s.language || 'fr';
    r.lang = lang;
    r.dir = lang === 'ar' ? 'rtl' : 'ltr';
  } catch (e) {
    document.documentElement.classList.add('dark');
  }
})();
`;

export default function RootLayout({children}: { children: React.ReactNode }) {
  return (
    <html lang="fr" className="dark" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com"/>
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous"/>
        <link
          href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="flex h-screen bg-background text-foreground font-sans">
        <script dangerouslySetInnerHTML={{__html: themeBootstrap}}/>
        <SettingsProvider>
          <ThemeApplicator>
            <DatabaseProvider>
              <AuthProvider>
                <ProjectProvider>
                  <ActivityProvider>
                    <MarketProvider>
                      {children}
                    </MarketProvider>
                  </ActivityProvider>
                </ProjectProvider>
              </AuthProvider>
            </DatabaseProvider>
          </ThemeApplicator>
        </SettingsProvider>
      </body>
    </html>
  );
}
