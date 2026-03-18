import TicketButton from "./TicketButton";

export default function ResultCard({ record }) {
    const {
        ops_owner_name,
        ops_team_name,
        policy_id_or_app_id,
        application_or_policy_no,
        cx_tickets,
        insurer_tickets,
    } = record;

    return (
        <div className="border border-gray-200 rounded-xl p-5 shadow-sm bg-white space-y-4">
            {/* Metadata */}
            <div className="grid grid-cols-2 gap-x-6 gap-y-1 text-sm text-gray-700">
                <div><span className="font-semibold text-gray-500">Owner: </span>{ops_owner_name || "—"}</div>
                <div><span className="font-semibold text-gray-500">Team: </span>{ops_team_name || "—"}</div>
                <div><span className="font-semibold text-gray-500">Policy ID: </span>{policy_id_or_app_id || "—"}</div>
                <div><span className="font-semibold text-gray-500">Policy No: </span>{application_or_policy_no || "—"}</div>
            </div>

            <hr className="border-gray-100" />

            {/* CX Tickets */}
            <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-blue-600 mb-2">
                    Freshdesk CX Tickets
                </p>
                {cx_tickets.length === 0 ? (
                    <span className="text-sm text-gray-400 italic">None</span>
                ) : (
                    <div className="flex flex-wrap gap-2">
                        {cx_tickets.map((id) => (
                            <TicketButton key={id} ticketId={id} type="cx" />
                        ))}
                    </div>
                )}
            </div>

            {/* Insurer Tickets */}
            <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-emerald-600 mb-2">
                    Freshdesk Insurer Tickets
                </p>
                {insurer_tickets.length === 0 ? (
                    <span className="text-sm text-gray-400 italic">None</span>
                ) : (
                    <div className="flex flex-wrap gap-2">
                        {insurer_tickets.map((id) => (
                            <TicketButton key={id} ticketId={id} type="insurer" />
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
