import { useState } from "react";
import { Toaster } from "react-hot-toast";
import UploadSection from "./components/UploadSection";
import DownloadSection from "./components/DownloadSection";

export default function App() {
    const [hasData, setHasData] = useState(false);

    return (
        <div className="app-bg flex flex-col">
            <Toaster position="top-right" toastOptions={{ style: { fontSize: '14px' } }} />

            {/* ── Top Nav ── */}
            <header className="bg-white/70 backdrop-blur-md border-b border-gray-200 sticky top-0 z-50">
                <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <img src="/dittologo.png" alt="Ditto" className="h-8" />
                        <div className="h-6 w-px bg-gray-300" />
                        <h1 className="text-lg font-semibold text-gray-800 tracking-tight">
                            Ticket Lookup
                        </h1>
                    </div>
                    <span className="text-xs text-gray-400 hidden sm:block">
                        Internal Ops Tool
                    </span>
                </div>
            </header>

            {/* ── Main Content ── */}
            <main className="flex-1 flex flex-col">
                <div className="max-w-3xl w-full mx-auto px-6 py-10 flex flex-col gap-10 flex-1">

                    {/* Hero text */}
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900 tracking-tight">
                            Freshdesk Ticket Lookup
                        </h2>
                        <p className="text-gray-500 mt-1.5 text-sm leading-relaxed max-w-lg">
                            Upload your cases CSV, then download a processed Excel file with
                            clickable Freshdesk ticket URLs.
                        </p>
                    </div>

                    {/* Upload */}
                    <UploadSection onUploaded={() => setHasData(true)} />

                    {/* Divider */}
                    <div className="flex items-center gap-4">
                        <div className="flex-1 h-px bg-gray-200" />
                        <span className="text-xs font-medium text-gray-400 uppercase tracking-widest">
                            Download
                        </span>
                        <div className="flex-1 h-px bg-gray-200" />
                    </div>

                    {/* Download */}
                    <DownloadSection hasData={hasData} />

                    {/* Spacer to push footer down */}
                    <div className="flex-1" />
                </div>
            </main>

            {/* ── Footer ── */}
            <footer className="border-t border-gray-200 bg-white/50 backdrop-blur-sm">
                <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between text-xs text-gray-400">
                    <span>Ditto Insurance — Ops Tooling</span>
                    <span>v1.0</span>
                </div>
            </footer>
        </div>
    );
}
