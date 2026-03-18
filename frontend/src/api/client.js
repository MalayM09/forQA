import axios from "axios";

const client = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || "",
    timeout: 30000,
});

export const uploadCSV = (file) => {
    const form = new FormData();
    form.append("file", file);
    return client.post("/api/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
    });
};

export const lookupChatId = (chatId) =>
    client.get("/api/lookup", { params: { chat_id: chatId } });
