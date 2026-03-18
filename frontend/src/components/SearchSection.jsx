import { useState } from "react";
import toast from "react-hot-toast";
import { lookupChatId } from "../api/client";
import ResultCard from "./ResultCard";

export default function SearchSection() {
    const [chatId, setChatId] = useState("");
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [notFound, setNotFound] = useState(false);

    const handleSearch = async (e) => {
        e.preventDefault();
        if (!chatId.trim()) return;
        setLoading(true);
        setResults(null);
        setNotFound(false);
        try {
            const res = await lookupChatId(chatId.trim());
            setResults(res.data);
        } catch (err) {
            if (err.response?.status === 404) {
                setNotFound(true);
            } else {
                toast.error(err.response?.data?.detail || "Lookup failed.");
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <form onSubmit={handleSearch} className="flex gap-3">
                <input
                    type="text"
                    value={chatId}
                    onChange={(e) => setChatId(e.target.value.toUpperCase())}
                    placeholder="Enter Chat ID (e.g. CS57536)"
                    className="search-input flex-1 border border-gray-300 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono bg-white/80 backdrop-blur-sm transition-all"
                />
                <button
                    type="submit"
                    disabled={loading || !chatId.trim()}
                    className="px-6 py-3 bg-gray-900 text-white rounded-xl font-semibold text-sm hover:bg-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition-all flex items-center gap-2"
                >
                    {loading ? (
                        <>
                            <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                            </svg>
                            Searching
                        </>
                    ) : (
                        <>
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                            </svg>
                            Lookup
                        </>
                    )}
                </button>
            </form>

            {notFound && (
                <div className="text-center py-12 animate-fade-in">
                    <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-gray-100 mb-4">
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                        </svg>
                    </div>
                    <p className="font-semibold text-gray-600">
                        No records found for <span className="font-mono text-gray-800">{chatId}</span>
                    </p>
                    <p className="text-sm text-gray-400 mt-1.5">
                        Check the Chat ID and make sure a CSV has been uploaded.
                    </p>
                </div>
            )}

            {results && (
                <div className="space-y-4 animate-fade-in">
                    <p className="text-sm text-gray-500">
                        Found <strong>{results.records.length}</strong> record(s) for{" "}
                        <strong className="font-mono">{results.chat_id}</strong>
                    </p>
                    {results.records.map((record, i) => (
                        <ResultCard key={i} record={record} />
                    ))}
                </div>
            )}
        </div>
    );
}
