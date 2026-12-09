"use client";

import {AuthGuard} from "@/components/auth/auth-guard";
import {Sidebar} from "@/components/layout/sidebar";
import {Header} from "@/components/layout/header";
import {RightPanel} from "@/components/layout/right-panel";
import {StatusBar} from "@/components/layout/status-bar";

export default function AppLayout({children}: { children: React.ReactNode }) {
  return (
    <AuthGuard>
      <div className="flex h-screen w-full">
        <Sidebar/>
        <div className="flex flex-1 flex-col overflow-hidden">
          <Header/>
          <main className="flex-1 overflow-y-auto scrollbar-main">
            {children}
          </main>
          <StatusBar/>
        </div>
        <RightPanel/>
      </div>
    </AuthGuard>
  );
}
