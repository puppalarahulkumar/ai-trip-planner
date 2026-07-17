import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import './App.css';

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I am your AI Travel Planner. Where would you like to go?' }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [threadId, setThreadId] = useState(null);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    // 1. Add user message to the UI instantly
    const userMessage = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      // 2. Send the request to your Django API
      // Note: Added trailing slash to prevent Django 301 redirects!
      const response = await fetch('http://127.0.0.1:8000/api/maps', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMessage.content,
          thread_id: threadId // Send the thread ID if we have one
        }),
      });

      const data = await response.json();

      // 3. Save the thread ID so the AI remembers the conversation
      if (data.thread_id && !threadId) {
        setThreadId(data.thread_id);
      }

      // 4. Safely extract the last message from your exact JSON structure
      const messagesArray = data.data ? data.data.messages : data.messages;
      
      let replyText = "Sorry, I couldn't understand the response.";
      
      if (messagesArray && messagesArray.length > 0) {
        const lastMessageRaw = messagesArray[messagesArray.length - 1];
        
        // Handle LangGraph's different message formats
        if (typeof lastMessageRaw === "string") {
            replyText = lastMessageRaw;
        } else if (Array.isArray(lastMessageRaw)) {
            replyText = lastMessageRaw[1]; // Grabs text from ["assistant", "text"]
        } else if (lastMessageRaw.content) {
            replyText = lastMessageRaw.content; // Grabs text from AIMessage object
        }
      }

      // 5. Add the AI's reply to the UI
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: replyText }
      ]);

    } catch (error) {
      console.error('API Error:', error);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Sorry, I lost connection to the server. Is Django running?' }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <header className="chat-header">
        <h1>AI Trip Planner</h1>
        {threadId && <span className="session-badge">Session Active</span>}
      </header>

      <div className="chat-history">
        {messages.map((msg, index) => (
          <div key={index} className={`message-wrapper ${msg.role}`}>
            <div className={`message-bubble ${msg.role}`}>
              {/* ReactMarkdown magically converts the LLM's text into proper HTML */}
              <ReactMarkdown>{msg.content}</ReactMarkdown>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message-wrapper assistant">
            <div className="message-bubble typing">The AI is thinking...</div>
          </div>
        )}
      </div>

      <form onSubmit={sendMessage} className="chat-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default App;