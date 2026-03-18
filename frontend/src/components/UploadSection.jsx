import { useState, useRef } from "react";
import toast from "react-hot-toast";
import { uploadCSV } from "../api/client";

export default function UploadSection({ onUploaded }) {
    const [uploading, setUploading] = useState(false);
    const [rowCount, setRowCount] = useState(null);
    const [dragOver, setDragOver] = useState(false);
    const inputRef = useRef();

    const processFile = async (file) => {
        if (!file) return;
        if (!file.name.endsWith(".csv")) {
            toast.error("Please select a .csv file.");
            return;
        }
        setUploading(true);
        try {
            const res = await uploadCSV(file);
            const rows = res.data.rows_inserted;
            setRowCount(rows);
            toast.success(`Uploaded ${rows} rows successfully!`);
            onUploaded?.();
        } catch (err) {
            const msg =
                err.response?.data?.detail || "Upload failed. Please try again.";
            toast.error(msg);
        } finally {
            setUploading(false);
            if (inputRef.current) inputRef.current.value = "";
        }
    };

    const handleFile = (e) => processFile(e.target.files[0]);

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);
        processFile(e.dataTransfer.files[0]);
    };

    return (
        <div
            className={`upload-zone rounded-2xl p-10 text-center cursor-pointer ${dragOver ? "border-blue-500 bg-blue-50/60" : ""
                }`}
            onClick={() => !uploading && inputRef.current.click()}
            onDragOver={(e) => {
                e.preventDefault();
                setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
        >
            <input
                ref={inputRef}
                type="file"
                accept=".csv"
                className="hidden"
                onChange={handleFile}
                disabled={uploading}
            />

            <div className="flex flex-col items-center gap-4">
                {/* SVG upload icon */}
                <div className="upload-icon">
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        className="h-10 w-10"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth={1.5}
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                        />
                    </svg>
                </div>

                <div>
                    <p className="text-gray-700 font-semibold text-sm">
                        {uploading ? "Uploading…" : "Drop your CSV here, or click to browse"}
                    </p>
                    <p className="text-xs text-gray-400 mt-1">
                        Accepts .csv files up to 20 MB
                    </p>
                </div>

                {rowCount !== null && (
                    <div className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-emerald-50 text-emerald-700 rounded-full text-xs font-semibold animate-fade-in">
                        <svg
                            xmlns="http://www.w3.org/2000/svg"
                            className="h-3.5 w-3.5"
                            viewBox="0 0 20 20"
                            fill="currentColor"
                        >
                            <path
                                fillRule="evenodd"
                                d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                                clipRule="evenodd"
                            />
                        </svg>
                        {rowCount} rows loaded
                    </div>
                )}
            </div>
        </div>
    );
}
