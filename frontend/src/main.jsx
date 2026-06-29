import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { FileText, LogOut, Search, Send, UploadCloud } from "lucide-react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }
  return response.json();
}

function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const session = await request("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username }),
      });
      sessionStorage.setItem("note-session", JSON.stringify(session));
      onLogin(session);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-shell">
      <section className="login-panel">
        <div>
          <p className="eyebrow">MVP Workspace</p>
          <h1>AI Note Summarizer</h1>
          <p className="login-copy">Capture long notes and return to the main ideas faster.</p>
        </div>
        <form onSubmit={submit} className="login-form">
          <label htmlFor="username">Username</label>
          <input
            id="username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="student.demo"
            minLength={2}
          />
          {error && <p className="error">{error}</p>}
          <button type="submit" disabled={loading}>
            <Send size={18} />
            {loading ? "Signing in..." : "Enter Dashboard"}
          </button>
        </form>
      </section>
    </main>
  );
}

function Dashboard({ session, onLogout }) {
  const [notes, setNotes] = useState([]);
  const [selected, setSelected] = useState(null);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [query, setQuery] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const owner = session.username;

  async function loadNotes(searchTerm = "") {
    const path = searchTerm
      ? `/notes/search?owner=${encodeURIComponent(owner)}&q=${encodeURIComponent(searchTerm)}`
      : `/notes?owner=${encodeURIComponent(owner)}`;
    const data = await request(path);
    setNotes(data.notes);
    setSelected((current) => data.notes.find((note) => note.id === current?.id) || data.notes[0] || null);
  }

  useEffect(() => {
    loadNotes().catch((err) => setMessage(err.message));
  }, []);

  async function submitText(event) {
    event.preventDefault();
    setMessage("");
    setLoading(true);
    try {
      const note = await request("/notes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ owner, title: title || "Untitled note", content }),
      });
      setTitle("");
      setContent("");
      await loadNotes();
      setSelected(note);
    } catch (err) {
      setMessage(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function submitFile(event) {
    event.preventDefault();
    if (!file) return;

    setMessage("");
    setLoading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const note = await request(`/notes/upload?owner=${encodeURIComponent(owner)}`, {
        method: "POST",
        body: form,
      });
      setFile(null);
      event.currentTarget.reset();
      await loadNotes();
      setSelected(note);
    } catch (err) {
      setMessage(err.message);
    } finally {
      setLoading(false);
    }
  }

  const selectedDate = useMemo(() => {
    if (!selected) return "";
    return new Intl.DateTimeFormat(undefined, {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(new Date(selected.created_at));
  }, [selected]);

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand-row">
          <FileText size={24} />
          <div>
            <strong>Note Summarizer</strong>
            <span>{owner}</span>
          </div>
        </div>
        <form
          className="search"
          onSubmit={(event) => {
            event.preventDefault();
            loadNotes(query).catch((err) => setMessage(err.message));
          }}
        >
          <Search size={18} />
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search notes" />
        </form>
        <div className="note-list">
          {notes.map((note) => (
            <button
              key={note.id}
              className={selected?.id === note.id ? "note-item active" : "note-item"}
              onClick={() => setSelected(note)}
            >
              <strong>{note.title}</strong>
              <span>{note.summary.replace(/^- /, "").slice(0, 86)}</span>
            </button>
          ))}
          {!notes.length && <p className="empty">No notes yet.</p>}
        </div>
        <button className="ghost-button" onClick={onLogout}>
          <LogOut size={18} />
          Sign out
        </button>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Dashboard</p>
            <h1>Upload or paste a note</h1>
          </div>
          <span className="status-pill">{notes.length} saved</span>
        </header>

        <div className="panels">
          <section className="composer">
            <form onSubmit={submitText} className="note-form">
              <label htmlFor="title">Title</label>
              <input id="title" value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Research notes" />
              <label htmlFor="content">Note text</label>
              <textarea
                id="content"
                value={content}
                onChange={(event) => setContent(event.target.value)}
                placeholder="Paste at least 20 characters..."
              />
              <button type="submit" disabled={loading || content.trim().length < 20}>
                <Send size={18} />
                {loading ? "Summarizing..." : "Summarize Note"}
              </button>
            </form>

            <form onSubmit={submitFile} className="upload-form">
              <label htmlFor="file">Upload .txt file</label>
              <div className="file-row">
                <input id="file" type="file" accept=".txt,text/plain" onChange={(event) => setFile(event.target.files?.[0] || null)} />
                <button type="submit" disabled={loading || !file}>
                  <UploadCloud size={18} />
                  Upload
                </button>
              </div>
            </form>
            {message && <p className="error">{message}</p>}
          </section>

          <section className="summary-panel">
            {selected ? (
              <>
                <div className="summary-head">
                  <div>
                    <p className="eyebrow">AI Summary</p>
                    <h2>{selected.title}</h2>
                  </div>
                  <time>{selectedDate}</time>
                </div>
                <div className="summary-text">
                  {selected.summary.split("\n").map((line) => (
                    <p key={line}>{line}</p>
                  ))}
                </div>
                <details>
                  <summary>Original note</summary>
                  <p>{selected.content}</p>
                </details>
              </>
            ) : (
              <div className="placeholder">
                <FileText size={36} />
                <p>Create or upload a note to see its summary here.</p>
              </div>
            )}
          </section>
        </div>
      </section>
    </main>
  );
}

function App() {
  const [session, setSession] = useState(() => {
    const cached = sessionStorage.getItem("note-session");
    return cached ? JSON.parse(cached) : null;
  });

  function logout() {
    sessionStorage.removeItem("note-session");
    setSession(null);
  }

  return session ? <Dashboard session={session} onLogout={logout} /> : <Login onLogin={setSession} />;
}

createRoot(document.getElementById("root")).render(<App />);

