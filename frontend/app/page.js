
"use client";

import { useState, useEffect } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL;
const STORAGE_KEY = "ollama_agent_conversation_id";

const DEFAULT_CONVERSATION_ID =
  "9711f0aa-c190-4b02-86ef-601fa2949839";

export default function Home() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [conversations, setConversations] = useState([]);

  const [conversationId, setConversationId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [restoring, setRestoring] = useState(true);
  const [error, setError] = useState("");

  // ======================================
  // 1. FETCH CONVERSATION LIST
  // ======================================

  const loadConversations = async () => {
    try {
      const response = await fetch(`${API_URL}/conversations`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to load conversations.");
      }

      setConversations(data.conversations || []);
    } catch (err) {
      setError(err.message);
    }
  };

  // ======================================
  // 2. LOAD A SELECTED CONVERSATION
  // ======================================

  const loadConversation = async (id) => {
    if (loading) return;

    setRestoring(true);
    setError("");
    setMessages([]);
    setConversationId(id);

    localStorage.setItem(STORAGE_KEY, id);

    try {
      const response = await fetch(
        `${API_URL}/conversations/${id}/messages`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to load conversation."
        );
      }

      setMessages(data.messages || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setRestoring(false);
    }
  };

  // ======================================
  // 3. RESTORE LAST ACTIVE CONVERSATION
  // ======================================

  useEffect(() => {
    let cancelled = false;

    async function initializeApp() {
      try {
        const savedId =
          localStorage.getItem(STORAGE_KEY) ||
          DEFAULT_CONVERSATION_ID;

        localStorage.setItem(STORAGE_KEY, savedId);

        if (!cancelled) {
          setConversationId(savedId);
        }

        const [listResponse, messagesResponse] = await Promise.all([
          fetch(`${API_URL}/conversations`),
          fetch(`${API_URL}/conversations/${savedId}/messages`),
        ]);

        const listData = await listResponse.json();
        const messagesData = await messagesResponse.json();

        if (!listResponse.ok) {
          throw new Error(
            listData.detail || "Failed to load conversations."
          );
        }

        if (!messagesResponse.ok) {
          throw new Error(
            messagesData.detail || "Failed to restore conversation."
          );
        }

        if (!cancelled) {
          setConversations(listData.conversations || []);
          setMessages(messagesData.messages || []);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setRestoring(false);
        }
      }
    }

    initializeApp();

    return () => {
      cancelled = true;
    };
  }, []);

  // ======================================
  // 4. SEND MESSAGE
  // ======================================

  const sendMessage = async (e) => {
    e.preventDefault();

    const userMessage = input.trim();

    if (!userMessage || loading || !conversationId) {
      return;
    }

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userMessage },
    ]);

    setInput("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: userMessage,
          conversation_id: conversationId,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Something went wrong."
        );
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.ai_response,
        },
      ]);

      await loadConversations();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // ======================================
  // 5. START NEW CHAT
  // ======================================

  const startNewConversation = () => {
    if (loading) return;

    const newId = crypto.randomUUID();

    localStorage.setItem(STORAGE_KEY, newId);

    setConversationId(newId);
    setMessages([]);
    setInput("");
    setError("");
    setRestoring(false);
  };

  // ======================================
  // 6. DELETE CONVERSATION
  // ======================================

  const removeConversation = async (id) => {
    if (loading) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) return;

    try {
      const response = await fetch(
        `${API_URL}/conversations/${id}`,
        {
          method: "DELETE",
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to delete conversation."
        );
      }

      const updatedList = conversations.filter(
        (conversation) => conversation.id !== id
      );

      setConversations(updatedList);

      if (conversationId === id) {
        startNewConversation();
      }
    } catch (err) {
      setError(err.message);
    }
  };

  // ======================================
  // 7. COPY CONVERSATION ID
  // ======================================

  const copyConversationId = async () => {
    if (!conversationId) return;

    try {
      await navigator.clipboard.writeText(conversationId);
    } catch {
      setError("Unable to copy Conversation ID.");
    }
  };

  // ======================================
  // 8. USER INTERFACE
  // ======================================

  return (
    <main className="flex min-h-screen flex-col bg-slate-950 text-white md:flex-row">

      {/* SIDEBAR */}

      <aside className="flex w-full shrink-0 flex-col border-b border-slate-800 bg-slate-900 p-4 md:h-screen md:w-72 md:border-b-0 md:border-r">

        <h1 className="mb-5 text-xl font-bold">
          Ollama AI Agent
        </h1>

        <button
          onClick={startNewConversation}
          disabled={loading}
          className="mb-6 flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold hover:bg-blue-500 disabled:opacity-40"
        >
          <span>+</span>
          New Chat
        </button>

        <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Your Conversations
        </p>

        <div className="flex-1 space-y-2 overflow-y-auto">

          {conversations.length === 0 && (
            <p className="text-sm text-slate-500">
              No saved conversations yet.
            </p>
          )}

          {conversations.map((conversation) => (
            <div
              key={conversation.id}
              className={`group flex items-center gap-2 rounded-lg p-2 ${
                conversationId === conversation.id
                  ? "bg-slate-700"
                  : "hover:bg-slate-800"
              }`}
            >
              <button
                onClick={() =>
                  loadConversation(conversation.id)
                }
                disabled={loading || restoring}
                className="min-w-0 flex-1 truncate text-left text-sm text-slate-200 disabled:opacity-50"
                title={conversation.title}
              >
                {conversation.title}
              </button>

              <button
                onClick={() =>
                  removeConversation(conversation.id)
                }
                disabled={loading}
                title="Delete conversation"
                className="rounded px-2 py-1 text-slate-500 hover:bg-red-500/20 hover:text-red-400"
              >
                ×
              </button>
            </div>
          ))}

        </div>

        <div className="mt-4 border-t border-slate-800 pt-4">
          <p className="text-xs text-slate-500">
            Powered by Qwen 2.5 3B
          </p>
          <p className="mt-1 text-xs text-green-400">
            ● Local AI Agent
          </p>
        </div>

      </aside>

      {/* MAIN CHAT AREA */}

      <section className="flex min-h-[70vh] min-w-0 flex-1 flex-col md:h-screen">

        {/* HEADER */}

        <header className="border-b border-slate-800 p-4">

          <h2 className="text-lg font-semibold">
            AI Assistant
          </h2>

          <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-slate-400">

            <span>Conversation ID:</span>

            <code className="break-all rounded bg-slate-800 px-2 py-1 text-blue-300">
              {conversationId || "Loading..."}
            </code>

            <button
              onClick={copyConversationId}
              disabled={!conversationId}
              className="rounded bg-blue-600 px-3 py-1 text-white hover:bg-blue-500 disabled:opacity-40"
            >
              Copy
            </button>

          </div>

        </header>

        {/* MESSAGES */}

        <div className="flex-1 space-y-5 overflow-y-auto p-4 md:p-8">

          {restoring && (
            <p className="py-8 text-center text-sm text-slate-400">
              Loading conversation...
            </p>
          )}

          {!restoring && messages.length === 0 && (
            <div className="flex min-h-64 flex-col items-center justify-center text-center">

              <div className="mb-4 text-5xl">🤖</div>

              <h2 className="text-xl font-semibold">
                How can I help you?
              </h2>

              <p className="mt-2 max-w-md text-sm text-slate-400">
                Ask me to calculate GST, add numbers,
                calculate discounts, or answer general questions.
              </p>

            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${
                message.role === "user"
                  ? "justify-end"
                  : "justify-start"
              }`}
            >
              <div
                className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-7 ${
                  message.role === "user"
                    ? "bg-blue-600 text-white"
                    : "border border-slate-700 bg-slate-900 text-slate-200"
                }`}
              >
                {message.content}
              </div>
            </div>
          ))}

          {loading && (
            <p className="text-sm text-slate-400">
              AI Agent is thinking...
            </p>
          )}

        </div>

        {/* ERROR */}

        {error && (
          <div className="mx-4 mb-3 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">
            {error}
          </div>
        )}

        {/* MESSAGE INPUT */}

        <form
          onSubmit={sendMessage}
          className="m-4 flex gap-3 rounded-2xl border border-slate-700 bg-slate-900 p-3"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask your AI agent something..."
            disabled={loading || restoring || !conversationId}
            className="min-w-0 flex-1 bg-transparent px-2 text-sm outline-none placeholder:text-slate-500 disabled:opacity-50"
          />

          <button
            type="submit"
            disabled={
              loading ||
              restoring ||
              !input.trim() ||
              !conversationId
            }
            className="rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {loading ? "Thinking..." : "Send"}
          </button>
        </form>

      </section>

    </main>
  );
}
