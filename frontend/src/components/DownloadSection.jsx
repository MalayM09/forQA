import { useState } from "react";
import toast from "react-hot-toast";

export default function DownloadSection({ hasData }) {
    const [downloading, setDownloading] = useState(false);

    const handleDownload = async () => {
        if (!hasData) return;
        setDownloading(true);
        try {
            const baseUrl = import.meta.env.VITE_API_BASE_URL || "";
            const response = await fetch(`${baseUrl}/api/download`);

            if (!response.ok) {
                const err = await response.json().catch(() => null);
                throw new Error(err?.detail || "Download failed.");
            }

            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = "freshdesk_tickets.xlsx";
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);

            toast.success("Excel downloaded!");
        } catch (err) {
            toast.error(err.message || "Download failed.");
        } finally {
            setDownloading(false);
        }
    };

    return (
        <div className="text-center space-y-4 animate-fade-in">
            <button
                onClick={handleDownload}
                disabled={!hasData || downloading}
                className={`inline-flex items-center gap-2.5 px-8 py-3.5 rounded-xl font-semibold text-sm transition-all ${hasData
                    ? "bg-gray-900 text-white hover:bg-gray-700 shadow-sm hover:shadow-md"
                    : "bg-gray-200 text-gray-400 cursor-not-allowed"
                    } disabled:opacity-50 disabled:cursor-not-allowed`}
            >
                {/* Download icon */}
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={1.8}
                >
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
                    />
                </svg>
                {downloading ? "Downloading…" : "Download Processed Excel"}
            </button>

            {hasData ? (
                <p className="text-xs text-gray-400">
                    Ticket numbers will be replaced with clickable Freshdesk URLs
                </p>
            ) : (
                <p className="text-xs text-gray-400">
                    Upload a CSV first to enable download
                </p>
            )}
        </div>
    );
}
