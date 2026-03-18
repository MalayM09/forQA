const FRESHDESK_BASE = "https://ditto.freshdesk.com/a/tickets";

export default function TicketButton({ ticketId, type }) {
    const url = `${FRESHDESK_BASE}/${ticketId}`;
    const colorClass =
        type === "cx"
            ? "bg-blue-600 hover:bg-blue-700 text-white"
            : "bg-emerald-600 hover:bg-emerald-700 text-white";

    return (
        <a
            href={url}
            target="_blank"
            rel="noopener noreferrer"
            className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${colorClass}`}
        >
            <span>#{ticketId}</span>
            <svg
                xmlns="http://www.w3.org/2000/svg"
                className="h-3 w-3 opacity-75"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
            >
                <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                />
            </svg>
        </a>
    );
}
