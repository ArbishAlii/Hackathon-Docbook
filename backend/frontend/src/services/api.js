/**
 * API service for the RAG Chatbot frontend
 * Handles communication with the backend API
 */

class ApiService {
    constructor(baseUrl) {
        this.baseUrl = baseUrl;
    }

    /**
     * Send a message to the chatbot
     */
    async sendMessage(sessionToken, message, selectedText = null) {
        const response = await fetch(`${this.baseUrl}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_token: sessionToken,
                message: message,
                selected_text: selectedText
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }

    /**
     * Get chat history for a session
     */
    async getChatHistory(sessionToken) {
        const response = await fetch(`${this.baseUrl}/api/chat/history?session_token=${encodeURIComponent(sessionToken)}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }

    /**
     * Check API health
     */
    async checkHealth() {
        const response = await fetch(`${this.baseUrl}/api/health`, {
            method: 'GET'
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }
}

export default ApiService;