import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  CircleAlert,
  Plus,
  Check,
  X,
  GitBranch,
  FileCode2,
  ChevronRight,
  RefreshCw,
} from "lucide-react";
import "./style.css";
type Run = {
  id: string;
  job: string;
  created: string;
  review: string;
  revision: number;
  result: null | {
    category: string;
    line: number | null;
    quote: string;
    engine: string;
    tools?: string[];
    action: string;
  };
};
type Evidence = {
  log: string;
  diff: string;
  spans: { name: string; message: string; failed: boolean }[];
};
const example = {
  job: "billing-api / integration #184",
  log: [
    "Checkout completed",
    "Installing packages",
    "Starting integration tests",
    "Applying migration 024",
    "SQLSTATE 42P01: relation invoices does not exist",
    "Test runner stopped",
    "Process completed with exit code 1",
  ].join("\n"),
  diff: "- FROM invoice\n+ FROM invoices",
  otlp: {
    resourceSpans: [
      {
        scopeSpans: [
          {
            spans: [
              { name: "checkout", status: { code: 1 } },
              {
                name: "test / database",
                status: {
                  code: 2,
                  message: "relation invoices does not exist",
                },
              },
            ],
          },
        ],
      },
    ],
  },
};
async function call(path: string, payload?: object) {
  const res = await fetch(
    "/api/runs" + path,
    payload
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      : {},
  );
  const data = await res.json();
  if (!res.ok)
    throw Error(
      typeof data.detail === "string"
        ? data.detail
        : "Check the supplied fields.",
    );
  return data;
}
function App() {
  const [runs, list] = useState<Run[]>([]),
    [id, select] = useState(""),
    [ev, show] = useState<Evidence>(),
    [tab, setTab] = useState("Log"),
    [form, toggle] = useState(false),
    [status, msg] = useState(""),
    [waiting, wait] = useState(false);
  const item = runs.find((r) => r.id === id),
    result = item?.result;
  async function load(key?: string) {
    const rows: Run[] = await call("");
    list(rows);
    select(key || rows[0]?.id || "");
  }
  useEffect(() => {
    load().catch((e) => msg(String(e)));
  }, []);
  useEffect(() => {
    let ok = true;
    show(undefined);
    setTab("Log");
    if (id)
      call("/" + id)
        .then((d) => {
          if (ok) show(d);
        })
        .catch((e) => msg(String(e)));
    return () => {
      ok = false;
    };
  }, [id, item?.revision]);
  async function send(path: string, body: object) {
    wait(true);
    msg("");
    try {
      const r = await call(path, body);
      await load(r.id || id);
      toggle(false);
    } catch (e) {
      msg(String(e));
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <header>
        <div className="wrap bar">
          <strong>
            <Activity />
            BuildTrace
          </strong>
          <button className="primary" onClick={() => toggle(true)}>
            <Plus />
            Import build
          </button>
        </div>
      </header>
      <main className="wrap">
        <div className="bar">
          <h1>Failure review</h1>
          <button onClick={() => load(id).catch((e) => msg(String(e)))}>
            <RefreshCw />
            Refresh
          </button>
        </div>
        {status && <p role="alert">{status}</p>}
        {form && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const data = Object.fromEntries(new FormData(e.currentTarget));
              try {
                send("", {
                  ...data,
                  otlp: JSON.parse(String(data.otlp) || "{}"),
                });
              } catch {
                msg("Invalid OTLP JSON");
              }
            }}
          >
            <div className="bar">
              <h2>Import a failed job</h2>
              <button type="button" onClick={() => toggle(false)}>
                <X />
                Cancel
              </button>
            </div>
            <p>Use sanitized logs only. Evidence is stored in PostgreSQL.</p>
            <label>
              Workflow and build number
              <input name="job" required maxLength={120} />
            </label>
            <label>
              Job log
              <textarea name="log" required rows={5} maxLength={250000} />
            </label>
            <label>
              Source diff (optional)
              <textarea name="diff" />
            </label>
            <label>
              OpenTelemetry JSON (optional)
              <textarea name="otlp" />
            </label>
            <button disabled={waiting} className="primary">
              Analyze build
            </button>
          </form>
        )}
        <div className="layout">
          <aside>
            <div className="bar">
              <small>RECENT BUILDS</small>
              <b>{runs.length}</b>
            </div>
            {runs.map((r) => (
              <button
                key={r.id}
                className={"build " + (r.id === id ? "chosen" : "")}
                onClick={() => select(r.id)}
              >
                <CircleAlert />
                <div>
                  {r.job}
                  <small>
                    {new Date(r.created).toLocaleString()} · {r.review}
                  </small>
                </div>
                <ChevronRight />
              </button>
            ))}
            <button disabled={waiting} onClick={() => send("", example)}>
              <Plus />
              Load sample failure
            </button>
          </aside>
          {!item ? (
            <section>
              <GitBranch />
              <h2>Investigate a failed workflow</h2>
              <p>
                Import a job log or try the sample database migration failure.
                Review the cited line before approving a handoff.
              </p>
            </section>
          ) : (
            <article>
              <section>
                <div className="bar">
                  <small>
                    <GitBranch /> {item.job}
                  </small>
                  <em>{item.review}</em>
                </div>
                <h2>
                  {result
                    ? result.category === "unknown"
                      ? "Insufficient evidence"
                      : result.category + " failure"
                    : "Analysis required"}
                </h2>
                <p>{result?.action}</p>
                {result?.tools && (
                  <small>Evidence · {result.tools.join(" → ")}</small>
                )}
                {!result && (
                  <p>Run analysis on the latest evidence before review.</p>
                )}
                {result?.line && (
                  <code>
                    Line {result.line} · {result.quote}
                  </code>
                )}
                <div className="actions">
                  <small>{result?.engine}</small>
                  {item.review === "pending" && result?.line ? (
                    <>
                      <button
                        disabled={waiting}
                        onClick={() =>
                          send(
                            "/" + id + "/rejected?revision=" + item.revision,
                            {},
                          )
                        }
                      >
                        <X />
                        Reject
                      </button>
                      <button
                        disabled={waiting}
                        className="primary"
                        onClick={() =>
                          send(
                            "/" + id + "/approved?revision=" + item.revision,
                            {},
                          )
                        }
                      >
                        <Check />
                        Approve handoff
                      </button>
                    </>
                  ) : (
                    <button
                      disabled={waiting}
                      onClick={() => send("/" + id + "/analyze", {})}
                    >
                      Analyze again
                    </button>
                  )}
                </div>
                {item.review === "approved" && (
                  <a
                    href={"/api/runs/" + id + "/handoff"}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View approved handoff ↗
                  </a>
                )}
              </section>
              <section>
                <h3>
                  <FileCode2 />
                  Evidence timeline
                </h3>
                <nav>
                  {["Log", "Spans", "Diff"].map((v) => (
                    <button
                      key={v}
                      className={tab === v ? "sel" : ""}
                      onClick={() => setTab(v)}
                    >
                      {v}
                    </button>
                  ))}
                </nav>
                {tab === "Spans" && (
                  <details>
                    <summary>Connect an OTLP exporter</summary>
                    <pre>{`POST ${window.location.origin}/v1/traces\nX-BuildTrace-Run-ID: ${id}`}</pre>
                    <p>
                      Send uncompressed JSON or protobuf. Refresh after export,
                      then analyze again.
                    </p>
                  </details>
                )}
                {ev && tab === "Log" && (
                  <div className="log">
                    {ev.log.split("\n").map((t, i) => (
                      <div
                        className={result?.line === i + 1 ? "hit" : ""}
                        key={i}
                      >
                        <span>{i + 1}</span>
                        {t}
                      </div>
                    ))}
                  </div>
                )}
                {ev && tab === "Diff" && (
                  <pre>{ev.diff || "No source diff attached."}</pre>
                )}
                {ev &&
                  tab === "Spans" &&
                  (ev.spans.length ? (
                    ev.spans.map((s, i) => (
                      <p key={i}>
                        {s.failed ? "Failed" : "OK"} · {s.name} {s.message}
                      </p>
                    ))
                  ) : (
                    <p>No spans attached.</p>
                  ))}
              </section>
            </article>
          )}
        </div>
        <footer>
          Review only · Approval releases a diagnostic note. No code is
          executed.
        </footer>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
