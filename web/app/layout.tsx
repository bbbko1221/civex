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
  title: "BTP AI Suite",
  description: "Plateforme BTP AI Suite",
};

export default function RootLayout({children}: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body className="flex h-screen bg-background text-foreground font-sans">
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
