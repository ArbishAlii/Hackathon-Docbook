import React, { useState, useEffect, useRef } from 'react';
import './ChatWidget.css';

/**
 * ChatWidget component for the RAG Chatbot
 * Provides an interface for users to ask questions and receive responses
 */
const ChatWidget = ({ backendUrl = 'http://localhost:8000' }) => {
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([]);
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [selectedText, setSelectedText] = useState('');
    const messagesEndRef = useRef(null);

    // Function to scroll to the bottom of the chat
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Function to handle sending a message
    const handleSend = async () => {
        if (!inputValue.trim() || isLoading) return;

        // Add user message to the chat
        const userMessage = {
            id: Date.now(),
            role: 'user',
            content: inputValue,
            timestamp: new Date().toISOString()
        };

        setMessages(prev => [...prev, userMessage]);
        setInputValue('');
        setIsLoading(true);

        try {
            // Prepare the request payload
            const payload = {
                session_token: getOrCreateSessionToken(),
                message: inputValue,
                selected_text: selectedText || null
            };

            // Send the message to the backend
            const response = await fetch(`${backendUrl}/api/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();

            // Add assistant message to the chat
            const assistantMessage = {
                id: Date.now() + 1,
                role: 'assistant',
                content: data.response,
                sources: data.sources,
                timestamp: new Date().toISOString()
            };

            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            console.error('Error sending message:', error);

            // Add error message to the chat
            const errorMessage = {
                id: Date.now() + 1,
                role: 'assistant',
                content: 'Sorry, I encountered an error processing your request. Please try again.',
                timestamp: new Date().toISOString()
            };

            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    // Function to handle pressing Enter key
    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    // Function to get or create a session token
    const getOrCreateSessionToken = () => {
        let token = localStorage.getItem('ragChatSessionToken');
        if (!token) {
            token = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('ragChatSessionToken', token);
        }
        return token;
    };

    // Function to get selected text when user clicks the button
    const handleGetSelection = () => {
        const selectedText = window.getSelection().toString().trim();
        if (selectedText) {
            setSelectedText(selectedText);
            // Optionally, pre-fill the input with a question about the selected text
            setInputValue(`Can you explain this: "${selectedText.substring(0, 50)}${selectedText.length > 50 ? '...' : ''}"?`);
        } else {
            alert('Please select some text on the page first.');
        }
    };

    // Clear selected text
    const clearSelectedText = () => {
        setSelectedText('');
    };

    return (
        <div className="chat-widget">
            {isOpen ? (
                <div className="chat-window">
                    <div className="chat-header">
                        <h3>RAG Chatbot</h3>
                        <button className="close-button" onClick={() => setIsOpen(false)}>
                            ×
                        </button>
                    </div>
                    
                    <div className="chat-messages">
                        {messages.map((message) => (
                            <div 
                                key={message.id} 
                                className={`message ${message.role}`}
                            >
                                <div className="message-content">
                                    {message.content}
                                    
                                    {message.role === 'assistant' && message.sources && message.sources.length > 0 && (
                                        <div className="sources">
                                            <details>
                                                <summary>Sources</summary>
                                                <ul>
                                                    {message.sources.map((source, index) => (
                                                        <li key={index}>
                                                            {source.chapter && <span>Chapter: {source.chapter}</span>}
                                                            {source.section && <span> | Section: {source.section}</span>}
                                                            {source.url && (
                                                                <a href={source.url} target="_blank" rel="noopener noreferrer">
                                                                    View Source
                                                                </a>
                                                            )}
                                                        </li>
                                                    ))}
                                                </ul>
                                            </details>
                                        </div>
                                    )}
                                </div>
                                <div className="timestamp">
                                    {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                </div>
                            </div>
                        ))}
                        {isLoading && (
                            <div className="message assistant">
                                <div className="message-content">
                                    <div className="typing-indicator">
                                        <span></span>
                                        <span></span>
                                        <span></span>
                                    </div>
                                </div>
                            </div>
                        )}
                        <div ref={messagesEndRef} />
                    </div>
                    
                    {selectedText && (
                        <div className="selected-text-preview">
                            <small>Selected text: "{selectedText.substring(0, 60)}{selectedText.length > 60 ? '...' : ''}"</small>
                            <button onClick={clearSelectedText} className="clear-selection">Clear</button>
                        </div>
                    )}
                    
                    <div className="chat-input-area">
                        <div className="input-controls">
                            <button 
                                className="selection-button" 
                                onClick={handleGetSelection}
                                title="Use selected text as context"
                            >
                                Use Selected Text
                            </button>
                        </div>
                        
                        <div className="input-container">
                            <textarea
                                value={inputValue}
                                onChange={(e) => setInputValue(e.target.value)}
                                onKeyPress={handleKeyPress}
                                placeholder="Ask a question about the book content..."
                                disabled={isLoading}
                                rows="2"
                            />
                            <button 
                                onClick={handleSend} 
                                disabled={!inputValue.trim() || isLoading}
                                className="send-button"
                            >
                                {isLoading ? 'Sending...' : 'Send'}
                            </button>
                        </div>
                    </div>
                </div>
            ) : (
                <button className="open-chat-button" onClick={() => setIsOpen(true)}>
                    💬 Ask the Book
                </button>
            )}
        </div>
    );
};

export default ChatWidget;