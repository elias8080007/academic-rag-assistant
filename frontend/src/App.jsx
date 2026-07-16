import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const API_BASE_URL = "http://127.0.0.1:8000";

const exampleQuestions = [
  "What does Georgia State say about tuition?",
  "How can I apply to Georgia State University?",
  "What courses are included in the computer science four-year plan?",
  "Where can I find semester calendars and exam schedules?",
  "What are the financial aid important dates?",
];

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(sessionStorage.getItem("token") || "");
const [authMode, setAuthMode] = useState("login");
const [fullName, setFullName] = useState("");
const [email, setEmail] = useState("");
const [password, setPassword] = useState("");
const [role, setRole] = useState("student");
const [authError, setAuthError] = useState("");
const [authSuccess, setAuthSuccess] = useState("");

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);
  const [chatError, setChatError] = useState("");

  useEffect(() => {
    async function loadCurrentUser() {
      if (!token) return;

      try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (!response.ok) {
          sessionStorage.removeItem("token");
          setToken("");
          setUser(null);
          return;
        }

        const data = await response.json();
        setUser(data);
      } catch {
        sessionStorage.removeItem("token");
        setToken("");
        setUser(null);
      }
    }

    loadCurrentUser();
  }, [token]);

  useEffect(() => {
    if (!user) {
      window.history.replaceState(null, "", "/");
      return;
    }

    window.history.replaceState({ protected: true }, "", "/portal");

    const handleBackButton = () => {
      if (!sessionStorage.getItem("token")) {
        setUser(null);
        setToken("");
        window.history.replaceState(null, "", "/");
      } else {
        window.history.pushState({ protected: true }, "", "/portal");
      }
    };

    window.addEventListener("popstate", handleBackButton);

    return () => {
      window.removeEventListener("popstate", handleBackButton);
    };
  }, [user]);
async function handleLogin(event) {
  event.preventDefault();
  setAuthError("");
  setAuthSuccess("");

  try {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    if (!response.ok) {
      throw new Error("Invalid email or password.");
    }

    const data = await response.json();

    sessionStorage.setItem("token", data.access_token);
    setToken(data.access_token);
    setUser(data.user);
    window.history.replaceState({ protected: true }, "", "/portal");
  } catch (error) {
    setAuthError(error.message);
  }
}
async function handleRegister(event) {
  event.preventDefault();
  setAuthError("");
  setAuthSuccess("");

  if (!fullName.trim()) {
    setAuthError("Please enter your full name.");
    return;
  }

  try {
    const registerResponse = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
        role,
      }),
    });

    if (!registerResponse.ok) {
      const errorData = await registerResponse.json();
      throw new Error(errorData.detail || "Could not create account.");
    }

    setAuthSuccess("Account created successfully. Signing you in...");

    const loginResponse = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email,
        password,
      }),
    });

    if (!loginResponse.ok) {
      throw new Error("Account created, but login failed. Please sign in manually.");
    }

    const data = await loginResponse.json();

    sessionStorage.setItem("token", data.access_token);
    setToken(data.access_token);
    setUser(data.user);
    window.history.replaceState({ protected: true }, "", "/portal");
  } catch (error) {if (!user)
    setAuthError(error.message);
  }
}

  function handleLogout() {
    sessionStorage.removeItem("token");
    setToken("");
    setUser(null);
    setQuestion("");
    setAnswer("");
    setSources([]);
    setStatus("");
    setChatError("");
    window.history.replaceState(null, "", "/");
  }

  async function askQuestion(event) {
    event.preventDefault();

    if (!question.trim()) {
      setChatError("Please enter a question.");
      return;
    }

    setLoading(true);
    setChatError("");
    setAnswer("");
    setSources([]);
    setStatus("");

    try {
      const response = await fetch(`${API_BASE_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          question,
          top_k: 3,
        }),
      });

      if (response.status === 401 || response.status === 403) {
        handleLogout();
        throw new Error("Your session expired. Please sign in again.");
      }

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      setAnswer(data.answer);
      setSources(data.sources || []);
      setStatus(data.status || "unknown");
    } catch (error) {
      setChatError(error.message || "Could not connect to the backend.");
      console.error(error);
    } finally {
      setLoading(false);
    }
  }

  function formatStatus(statusValue) {
    if (statusValue === "success") return "Answer generated";
    if (statusValue === "no_context") return "Insufficient information";
    if (statusValue === "llm_unavailable") return "AI model temporarily unavailable";
    if (statusValue === "llm_client_error") return "AI quota or client issue";
    if (statusValue === "unexpected_error") return "Unexpected error";
    return statusValue;
  }

  function getRelevanceLabel(distance) {
    if (distance <= 0.8) return "High relevance";
    if (distance <= 1.1) return "Medium relevance";
    return "Low relevance";
  }

if (!user) {
  return (
    <main className="login-page">
      <section className="login-left">
        <div className="university-mark">GSU</div>
        <h1>Academic RAG Portal</h1>
        <p>
          A source-grounded university advising assistant for students and
          administrators.
        </p>

        <div className="login-highlights">
          <div>
            <span>01</span>
            Ask academic questions from official university documents.
          </div>
          <div>
            <span>02</span>
            Review sources used for each answer.
          </div>
          <div>
            <span>03</span>
            Access role-based student and admin dashboards.
          </div>
        </div>
      </section>

      <section className="login-right">
        <div className="login-card">
          <p className="eyebrow">Secure portal access</p>

          <h2>{authMode === "login" ? "Sign in" : "Create account"}</h2>

          <p className="muted">
            {authMode === "login"
              ? "Sign in with your student or admin account."
              : "Create a new account to access the academic portal."}
          </p>

          <div className="auth-tabs">
            <button
              type="button"
              className={authMode === "login" ? "active" : ""}
              onClick={() => {
                setAuthMode("login");
                setAuthError("");
                setAuthSuccess("");
              }}
            >
              Sign in
            </button>

            <button
              type="button"
              className={authMode === "register" ? "active" : ""}
              onClick={() => {
                setAuthMode("register");
                setAuthError("");
                setAuthSuccess("");
              }}
            >
              Sign up
            </button>
          </div>

          <form
            onSubmit={authMode === "login" ? handleLogin : handleRegister}
            className="login-form"
          >
            {authMode === "register" && (
              <>
                <label>Full name</label>
                <input
                  value={fullName}
                  onChange={(event) => setFullName(event.target.value)}
                  type="text"
                  placeholder="Enter your full name"
                />
              </>
            )}

            <label>Email address</label>
            <input
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              type="email"
              placeholder="Enter your email"
            />

            <label>Password</label>
            <input
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              type="password"
              placeholder="Enter your password"
            />

            {authMode === "register" && (
              <>
                <label>Account type</label>
                <select
                  value={role}
                  onChange={(event) => setRole(event.target.value)}
                >
                  <option value="student">Student</option>
                  <option value="admin">Admin</option>
                </select>
              </>
            )}

            {authError && <div className="error">{authError}</div>}

            {authSuccess && <div className="success-message">{authSuccess}</div>}

            <button type="submit">
              {authMode === "login" ? "Sign in to portal" : "Create account"}
            </button>
          </form>
        </div>
      </section>
    </main>
  );
}

  return (
    <main className="portal-shell">
      <aside className="portal-sidebar">
        <div className="brand-block">
          <div className="brand-logo">AR</div>
          <div>
            <h2>AcademicRAG</h2>
            <p>University Portal</p>
          </div>
        </div>

        <nav className="portal-nav">
          <a href="#overview" className="active">
            Overview
          </a>
          {user.role === "student" && <a href="#assistant">AI Advisor</a>}
          {user.role === "admin" && <a href="#admin">Admin Console</a>}
          <a href="#sources">Sources</a>
          <a href="#profile">Profile</a>
        </nav>

        <div className="sidebar-footer">
          <p className="signed-label">Signed in as</p>
          <strong>{user.full_name}</strong>
          <span>{user.role}</span>
          <button onClick={handleLogout}>Logout</button>
        </div>
      </aside>

      <section className="portal-main">
        <header className="portal-topbar">
          <div>
            <p className="eyebrow">Georgia State University assistant</p>
            <h1>
              {user.role === "admin"
                ? "Admin Dashboard"
                : "Student Academic Dashboard"}
            </h1>
          </div>

          <div className="profile-chip">
            <span>{user.full_name.charAt(0).toUpperCase()}</span>
            <div>
              <strong>{user.full_name}</strong>
              <p>{user.email}</p>
            </div>
          </div>
        </header>

        <section className="stats-grid" id="overview">
          <article>
            <span>Indexed sources</span>
            <strong>13</strong>
            <p>Public GSU pages currently indexed</p>
          </article>

          <article>
            <span>Role</span>
            <strong>{user.role}</strong>
            <p>Access level for this session</p>
          </article>

          <article>
            <span>Status</span>
            <strong>Active</strong>
            <p>Session is protected by token login</p>
          </article>
        </section>

        {user.role === "admin" ? (
          <section className="panel-card" id="admin">
            <div className="section-header">
              <div>
                <p className="eyebrow">Administration</p>
                <h2>Document Management Console</h2>
              </div>
            </div>

            <div className="admin-grid">
              <article>
                <h3>Upload documents</h3>
                <p>
                  Later, admins will upload syllabi, policies, catalogs, and
                  schedules.
                </p>
              </article>

              <article>
                <h3>Re-index knowledge base</h3>
                <p>
                  Rebuild embeddings when documents are added, changed, or
                  removed.
                </p>
              </article>

              <article>
                <h3>Review sources</h3>
                <p>
                  Inspect document categories, departments, and indexing status.
                </p>
              </article>
            </div>
          </section>
        ) : (
          <section className="panel-card" id="assistant">
            <div className="section-header">
              <div>
                <p className="eyebrow">AI academic advisor</p>
                <h2>Ask a university question</h2>
              </div>
              <span className="secure-badge">Protected session</span>
            </div>

            <div className="examples">
              {exampleQuestions.map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => setQuestion(item)}
                >
                  {item}
                </button>
              ))}
            </div>

            <form onSubmit={askQuestion} className="question-form">
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Ask about tuition, admissions, CS plan, policies, calendars, or financial aid dates..."
                rows="5"
              />

              <button type="submit" disabled={loading}>
                {loading ? "Searching documents..." : "Ask Assistant"}
              </button>
            </form>

            {chatError && <div className="error">{chatError}</div>}

            {status && (
              <div className={`status ${status}`}>
                Status: {formatStatus(status)}
              </div>
            )}

            {answer && (
              <section className="answer-box">
                <h2>Answer</h2>
                <div className="markdown-answer">
                  <ReactMarkdown>{answer}</ReactMarkdown>
                </div>
              </section>
            )}

            {sources.length > 0 && (
              <section className="sources-box" id="sources">
                <h2>Sources used</h2>

                <div className="sources-list">
                  {sources.map((source) => (
                    <article key={source.source_number} className="source-card">
                      <div className="source-number">
                        Source {source.source_number}
                      </div>

                      <h3>{source.title}</h3>

                      <p>
                        <strong>Type:</strong> {source.document_type}
                      </p>

                      <p>
                        <strong>Department:</strong> {source.department}
                      </p>

                      <p>
                        <strong>University:</strong> {source.university}
                      </p>

                      <p>
                        <strong>Relevance:</strong>{" "}
                        {getRelevanceLabel(source.distance)}
                      </p>

                      <a href={source.url} target="_blank" rel="noreferrer">
                        Open official source
                      </a>
                    </article>
                  ))}
                </div>
              </section>
            )}
          </section>
        )}
        <section className="panel-card profile-section" id="profile">
  <div className="section-header">
    <div>
      <p className="eyebrow">Account profile</p>
      <h2>My Portal Profile</h2>
    </div>
  </div>

  <div className="profile-details">
    <p>
      <strong>Full name:</strong> {user.full_name}
    </p>

    <p>
      <strong>Email:</strong> {user.email}
    </p>

    <p>
      <strong>Role:</strong> {user.role}
    </p>

    <p>
      <strong>Session:</strong> Active
    </p>
  </div>
</section>
      </section>
    </main>
  );
}

export default App;